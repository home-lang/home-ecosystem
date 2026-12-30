#!/usr/bin/env python3
"""Run each discovered consumer against Home, retaining command logs and honest coverage."""
import argparse
import ctypes
import datetime as dt
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import time

import analyze
from discover import REPOSITORY, ROOT, SHA

SCRIPT_NAMES = ("build", "test", "smoke", "typecheck")
EXCLUDED_PARTS = {"node_modules", ".git", "vendor", "vendored", "fixtures", "__fixtures__", "test-fixtures"}
TEST_FILE = re.compile(r"(?:^|/)(?:[^/]+\.(?:test|spec)\.[cm]?[jt]sx?)$")
_DARWIN_PROC_PID_RUSAGE = None
_RUSAGE_INFO_V0 = 0
_RUSAGE_INFO_V0_PHYS_FOOTPRINT_U64_INDEX = 9  # offsetof(struct rusage_info_v0, ri_phys_footprint) == 72


def _darwin_phys_footprint_kib(pid):
    """Return macOS physical memory footprint (including compressed/swapped pages) in KiB."""
    global _DARWIN_PROC_PID_RUSAGE
    if sys.platform != "darwin":
        return 0
    if _DARWIN_PROC_PID_RUSAGE is None:
        try:
            lib = ctypes.CDLL("/usr/lib/libSystem.B.dylib")
            fn = lib.proc_pid_rusage
            fn.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_void_p]
            fn.restype = ctypes.c_int
            _DARWIN_PROC_PID_RUSAGE = fn
        except OSError:
            _DARWIN_PROC_PID_RUSAGE = False
    if not _DARWIN_PROC_PID_RUSAGE:
        return 0
    buf = (ctypes.c_uint64 * 16)()
    if _DARWIN_PROC_PID_RUSAGE(int(pid), _RUSAGE_INFO_V0, ctypes.byref(buf)) != 0:
        return 0
    return int(buf[_RUSAGE_INFO_V0_PHYS_FOOTPRINT_U64_INDEX]) // 1024


def process_tree_rss_kib(pid):
    # Sample descendants and same-group members too: package managers and build
    # scripts spawn workers (and detached sub-workers that stay in the session).
    # On macOS, also count phys_footprint so compressed/swapped memory cannot
    # slip past the sampled memory guard.
    rows = subprocess.check_output(["ps", "-axo", "pid=,ppid=,pgid=,rss="], text=True)
    processes = [tuple(map(int, line.split())) for line in rows.splitlines() if line.strip()]
    descendants = {pid} | {child for child, _, group, _ in processes if group == pid}
    while True:
        children = {child for child, parent, _, _ in processes if parent in descendants}
        added = children - descendants
        if not added:
            break
        descendants.update(added)
    total = 0
    for child, _, _, rss in processes:
        if child in descendants:
            total += max(rss, _darwin_phys_footprint_kib(child))
    return total


def terminate_process_group(process):
    # SIGKILL delivery and the root's wait() do not establish that every group
    # member has stopped. Orphans may still be running when the root is reaped.
    deadline = time.monotonic() + 5
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    process.wait(timeout=max(0.01, deadline - time.monotonic()))
    while True:
        rows = subprocess.check_output(["ps", "-axo", "pgid=,stat="], text=True,
                                       timeout=max(0.01, deadline - time.monotonic()))
        active = any(int(group) == process.pid and not state.startswith(("Z", "X"))
                     for group, state in (line.split() for line in rows.splitlines() if line.strip()))
        if not active:
            return
        if time.monotonic() >= deadline:
            raise RuntimeError(f"command process group {process.pid} did not stop after SIGKILL")
        time.sleep(0.01)


def process_group_snapshot(pgid):
    # Observe after cleanup failed; this is evidence, never permission to keep
    # running. comm excludes argument strings (which may contain credentials).
    snapshot = {"pgid": pgid, "platform": sys.platform,
                "sampled_at": dt.datetime.now(dt.timezone.utc).isoformat()}
    try:
        rows = subprocess.check_output(
            ["ps", "-axo", "pid=,ppid=,pgid=,stat=,etime=,wchan=,comm="],
            text=True, timeout=1)
        members = []
        for line in rows.splitlines():
            if not line.strip():
                continue
            pid, parent, group, state, elapsed, wait_channel, command = line.split(None, 6)
            if int(group) == pgid:
                members.append({"pid": int(pid), "ppid": int(parent), "pgid": int(group),
                                "state": state, "elapsed": elapsed,
                                "wait_channel": wait_channel, "command": Path(command).name})
        snapshot["members"] = members
    except Exception as error:
        # A missing/failed probe is not an empty process group. In particular,
        # retain the original cleanup exception when ps itself times out.
        snapshot["error"] = repr(error)
    return snapshot


def execute(argv, cwd, env, log, timeout, memory_limit_mb=3072):
    if not isinstance(memory_limit_mb, int) or isinstance(memory_limit_mb, bool) or memory_limit_mb <= 0:
        raise ValueError("command memory limit must be a positive integer in MiB")
    start = time.monotonic()
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("w") as stream:
        stream.write("$ " + json.dumps(argv) + "\n")
        stream.flush()
        try:
            process = subprocess.Popen(argv, cwd=cwd, env=env, stdout=stream,
                                       stderr=subprocess.STDOUT, start_new_session=True)
        except OSError as error:
            stream.write(str(error) + "\n")
            return {"status": "failed", "exit_code": 127, "seconds": 0, "log": log.name}
        peak_rss_kib = 0
        reason = None
        try:
            while process.poll() is None:
                peak_rss_kib = max(peak_rss_kib, process_tree_rss_kib(process.pid))
                if peak_rss_kib > memory_limit_mb * 1024:
                    reason = f"sampled command tree RSS exceeded {memory_limit_mb} MiB"
                    break
                remaining = timeout - (time.monotonic() - start)
                if remaining <= 0:
                    reason = "command time budget exhausted"
                    break
                try:
                    process.wait(timeout=min(0.1, remaining))
                except subprocess.TimeoutExpired:
                    pass
        finally:
            # Reap on limits, monitoring errors, AND normal exit (so tests that
            # spawn background servers in the command's process group never leak
            # orphans onto the host). Wait for the root's real exit code first
            # when it already exited normally, then sweep the process group.
            if reason is not None or process.poll() is None:
                try:
                    terminate_process_group(process)
                except Exception:
                    if reason:
                        stream.write(f"\nECOSYSTEM LIMIT: {reason}\n")
                    snapshot = process_group_snapshot(process.pid)
                    stream.write("ECOSYSTEM CLEANUP SNAPSHOT: " + json.dumps(snapshot) + "\n")
                    stream.flush()
                    raise
                code = process.wait()
            else:
                code = process.wait()
                try:
                    terminate_process_group(process)
                except Exception:
                    snapshot = process_group_snapshot(process.pid)
                    stream.write("ECOSYSTEM CLEANUP SNAPSHOT: " + json.dumps(snapshot) + "\n")
                    stream.flush()
                    raise
        status = "passed" if code == 0 else "failed"
        if reason == "command time budget exhausted":
            code, status = 124, "timed-out"
        elif reason is not None:
            status = "failed"
        stream.write(f"\nECOSYSTEM PEAK SAMPLED RSS: {peak_rss_kib} KiB; limit {memory_limit_mb} MiB\n")
        if reason:
            stream.write(f"ECOSYSTEM LIMIT: {reason}\n")
        stream.write(f"\nECOSYSTEM RESULT: {status}, exit {code}\n")
    result = {"status": status, "exit_code": code, "peak_sampled_rss_kib": peak_rss_kib,
              "memory_limit_mb": memory_limit_mb,
              "seconds": round(time.monotonic() - start, 3), "log": log.name}
    if reason:
        result["reason"] = reason
    return result


def tracked_files(checkout):
    return subprocess.check_output(["git", "ls-files", "-z"], cwd=checkout).decode().split("\0")[:-1]


def package_plan(checkout, files):
    scopes, omitted = [], []
    package_dirs = {Path(filename).parent.as_posix() for filename in files if Path(filename).name == "package.json"}
    for filename in files:
        path = Path(filename)
        if path.name not in ("package.json", "pantry.json"):
            continue
        directory = path.parent.as_posix()
        if path.name == "pantry.json" and directory in package_dirs:
            continue
        if EXCLUDED_PARTS.intersection(path.parts) or "test" in path.parts or "tests" in path.parts:
            omitted.append({"path": filename, "reason": "fixture/test/vendor manifest; tested through its owning package"})
            continue
        try:
            manifest = json.loads((checkout / filename).read_text())
        except (OSError, ValueError):
            omitted.append({"path": filename, "reason": "unparseable manifest JSON"})
            continue
        if not isinstance(manifest, dict):
            omitted.append({"path": filename, "reason": "manifest root is not a JSON object"})
            continue
        scripts = {name: manifest.get("scripts", {})[name] for name in SCRIPT_NAMES
                   if isinstance(manifest.get("scripts"), dict) and manifest.get("scripts", {}).get(name)}
        prefix = "" if directory == "." else directory + "/"
        tests = [p for p in files if p.startswith(prefix) and TEST_FILE.search(p)
                 and not EXCLUDED_PARTS.intersection(Path(p).parts)]
        # A test script that only echoes a placeholder does not substitute for actual tests.
        if not scripts.get("test") and tests:
            scripts["test"] = "bun test"
        entries = []
        # An existing source module is useful even if dist/ has not yet been built.
        for entry in ("src/index.ts", "src/index.js", "src/main.ts", "index.ts", "index.js"):
            if (checkout / directory / entry).is_file():
                entries.append(entry)
                break
        def export_targets(value):
            if isinstance(value, str):
                return [value]
            if isinstance(value, list):
                return [target for item in value for target in export_targets(item)]
            if isinstance(value, dict):
                return [target for key, item in value.items() if key != "types" for target in export_targets(item)]
            return []
        declared = [manifest.get(key) for key in ("source", "module", "main")]
        declared += export_targets(manifest.get("exports"))
        for entry in declared:
            if (isinstance(entry, str) and "*" not in entry and not entry.endswith(".d.ts")
                    and Path(entry).suffix in (".js", ".ts", ".mjs", ".cjs", ".mts", ".cts")
                    and entry not in entries):
                entries.append(entry)
        bins = manifest.get("bin", {})
        if isinstance(bins, str):
            bins = {manifest.get("name", "cli"): bins}
        if not isinstance(bins, dict):
            bins = {}
        if not scripts and not entries and not bins:
            omitted.append({"path": filename, "reason": "no build/test/smoke/typecheck scripts, source entry or CLI"})
            continue
        scopes.append({"directory": directory, "name": manifest.get("name", directory),
                       "manifest": path.name,
                       "scripts": scripts, "entries": entries, "bins": bins,
                       "test_file_count": len(tests)})
    return scopes, omitted


def make_shims(directory):
    directory.mkdir(parents=True, exist_ok=True)
    script = ROOT / "scripts" / "runtime.py"
    for name in ("home", "bun", "bunx", "node", "nodejs", "npm", "npx", "pnpm", "yarn"):
        target = directory / name
        target.write_text(f"#!{sys.executable}\nimport runpy, sys\n"
                          f"module = runpy.run_path({str(script)!r})\n"
                          f"sys.exit(module['main'](program={name!r}))\n")
        target.chmod(0o755)


def dependency_roots(checkout, scopes):
    """Install real workspaces once and independent nested apps separately."""
    candidates = {
        scope["directory"]
        for scope in scopes
        if (checkout / scope["directory"] / "package.json").is_file()
    }
    if (checkout / "package.json").is_file():
        candidates.add(".")
    covered, roots = set(), []
    for directory in sorted(candidates, key=lambda p: (len(Path(p).parts), p)):
        if directory in covered:
            continue
        roots.append(directory)
        pending = [directory]
        while pending:
            current = pending.pop()
            if current in covered:
                continue
            covered.add(current)
            manifest = json.loads((checkout / current / "package.json").read_text())
            patterns = manifest.get("workspaces", [])
            if isinstance(patterns, dict):
                patterns = patterns.get("packages", [])
            members = set()
            for pattern in [p for p in patterns if not p.startswith("!")]:
                for child in (checkout / current).glob(pattern):
                    if (child / "package.json").is_file() and child.resolve().is_relative_to(checkout.resolve()):
                        members.add(child.relative_to(checkout).as_posix())
            for pattern in [p[1:] for p in patterns if p.startswith("!")]:
                for child in (checkout / current).glob(pattern):
                    members.discard(child.relative_to(checkout).as_posix())
            pending.extend(sorted(members))
    return roots


def script_environment(base, location, checkout, shims=None):
    bins = []
    directory = location
    while directory.is_relative_to(checkout):
        bins.append(str(directory / "node_modules" / ".bin"))
        if directory == checkout:
            break
        directory = directory.parent
    # Runtime names must resolve to our router even when a dependency ships bun/node.
    prefix = [str(shims)] if shims else []
    return {**base, "PATH": os.pathsep.join([*prefix, *bins, base["PATH"]])}


def is_failure(result):
    return any(check["status"] not in ("passed", "not-applicable") for check in result["checks"])


def validate_repository(repo):
    if (not isinstance(repo.get("full_name"), str) or not REPOSITORY.fullmatch(repo["full_name"])
            or not isinstance(repo.get("sha"), str) or not SHA.fullmatch(repo["sha"])):
        raise ValueError("Only inventoried owner/repo names and immutable commit SHAs are accepted")


def resolved_home_sha(args):
    return getattr(args, "home_sha", None) or getattr(args, "engine_sha")


def resolved_home_bin(args):
    return getattr(args, "home_bin", None) or getattr(args, "home_tool")


def run_repository(repo, args, config, result=None):
    name = repo["full_name"]
    validate_repository(repo)
    home_sha = resolved_home_sha(args)
    home_bin = resolved_home_bin(args)
    slug = name.replace("/", "--")
    out = args.output / slug
    out.mkdir(parents=True, exist_ok=True)
    work = args.work / slug
    work.mkdir(parents=True, exist_ok=True)
    if result is None:
        result = {"repository": name, "sha": repo["sha"], "home_sha": home_sha, "engine_sha": home_sha,
                  "checks": [], "scopes": [], "omitted_manifests": []}
    provenance = home_bin.parent / "provenance.json"
    result["runtime_provenance"] = json.loads(provenance.read_text()) if provenance.is_file() else None
    deadline = time.monotonic() + config["repository_timeout_seconds"]
    bun_cache = work / "bun-cache"
    env = {**os.environ, "CI": "1", "GIT_TERMINAL_PROMPT": "0", "GIT_LFS_SKIP_SMUDGE": "1",
           "BUN_INSTALL_CACHE_DIR": str(bun_cache)}
    # Consumer scripts get no API credential, including on workflow_dispatch runs.
    for key in list(env):
        if key in {"GH_TOKEN", "GITHUB_TOKEN", "ACTIONS_RUNTIME_TOKEN", "ACTIONS_ID_TOKEN_REQUEST_TOKEN"}:
            env.pop(key)
    counter = 0

    def check(label, argv, cwd, check_env=None, lane="candidate", requires_engine=False):
        nonlocal counter
        counter += 1
        event_path = out / f"{counter:04d}.events.jsonl"
        run_env = {**(check_env or env), "ECOSYSTEM_EVENTS": str(event_path)}
        budget = min(config["command_timeout_seconds"], deadline - time.monotonic())
        if budget <= 0:
            record = {"status": "not-run", "reason": "repository time budget exhausted"}
        else:
            print(f"{name}: {lane}: {label}: starting {json.dumps(argv)} "
                  f"(timeout {budget:.3f}s, sampled RSS limit "
                  f"{config.get('command_memory_limit_mb', 3072)} MiB)", flush=True)
            log = out / f"{counter:04d}.log"
            result.setdefault("_attempted_checks", []).append({
                "label": label, "lane": lane, "command": argv, "cwd": str(cwd),
                "log": log.name, "events_log": event_path.name})
            try:
                record = execute(argv, cwd, run_env, log, budget,
                                 config.get("command_memory_limit_mb", 3072))
            except Exception as error:
                # A cleanup/monitoring failure leaves the exit status unknown.
                # Retain its command boundary before aborting the repository;
                # continuing could overlap work with an unconfirmed survivor.
                interrupted = {"label": label, "lane": lane, "command": argv,
                               "cwd": str(cwd), "status": "failed",
                               "reason": f"command monitoring or cleanup failed: {error!r}"}
                if log.is_file():
                    interrupted["log"] = log.name
                if event_path.is_file():
                    interrupted["events_log"] = event_path.name
                result["checks"].append(interrupted)
                print(f"{name}: {lane}: {label}: failed (command interrupted)", flush=True)
                raise
        events = [json.loads(line) for line in event_path.read_text().splitlines()] if event_path.exists() else []
        invocations = sum(e["kind"] in ("home", "zig-js") for e in events)
        record.update({"label": label, "lane": lane, "command": argv, "cwd": str(cwd),
                       "engine_invocations": invocations, "home_invocations": invocations})
        unsupported = [event["reason"] for event in events if event["kind"] == "unsupported"]
        if unsupported:
            record["unsupported_reasons"] = sorted(set(unsupported))
        if unsupported and not record.get("reason", "").startswith("sampled command tree RSS"):
            record.update(status="unsupported", reason="; ".join(sorted(set(unsupported))))
        elif requires_engine and record["status"] == "passed" and not record["engine_invocations"]:
            record.update(status="unsupported", reason="Command exited zero without executing JavaScript on Home")
        if record["status"] not in ("passed", "not-applicable"):
            if record.get("log") and (out / record["log"]).is_file():
                try:
                    raw_log = (out / record["log"]).read_bytes()[:262144].decode("utf-8", errors="replace")
                    diagnostic = analyze.extract_diagnostic(raw_log)
                    if diagnostic:
                        record["diagnostic"] = diagnostic
                except OSError:
                    pass
            if lane == "candidate":
                classified = analyze.classify_check(record)
                record["failure_category"] = classified["category"]
                record["failure_signature"] = classified["signature"]
        result["checks"].append(record)
        print(f"{name}: {lane}: {label}: {record['status']}", flush=True)
        return record["status"] == "passed"

    def clone(path):
        path.mkdir(exist_ok=True)
        return (check("git init", ["git", "init", "--quiet"], path, lane="setup")
                and check("fetch exact consumer SHA", ["git", "-c", "credential.helper=", "fetch", "--depth=1",
                          "https://github.com/" + name + ".git", repo["sha"]], path, lane="setup")
                and check("checkout", ["git", "checkout", "--quiet", "--detach", "FETCH_HEAD"], path, lane="setup"))

    candidate = work / "candidate"
    if not clone(candidate):
        return result
    files = tracked_files(candidate)
    scopes, omitted = package_plan(candidate, files)
    result.update(scopes=scopes, omitted_manifests=omitted,
                  native_build_files=[p for p in files if Path(p).name == "build.zig"])
    has_native_build = (candidate / "build.zig").is_file()

    def native_checks():
        if has_native_build:
            check("native Zig build", ["zig", "build"], candidate, lane="native-zig")
            if check("discover native Zig test steps", ["zig", "build", "--help"], candidate, lane="native-zig"):
                help_text = (out / result["checks"][-1]["log"]).read_text()
                if re.search(r"^\s+test(?:-parallel)?\s", help_text, re.MULTILINE):
                    step = "test-parallel" if re.search(r"^\s+test-parallel\s", help_text, re.MULTILINE) else "test"
                    check("native Zig tests", ["zig", "build", step], candidate, lane="native-zig")
                else:
                    result["checks"].append({"label": "native Zig tests", "lane": "native-zig",
                                              "status": "not-applicable", "reason": "No advertised test or test-parallel step"})

    shims = work / "shims"
    make_shims(shims)
    candidate_env = {**env, "PATH": str(shims) + os.pathsep + env["PATH"],
                     "ECOSYSTEM_HOME_BIN": str(home_bin),
                     "HOME_BIN": str(home_bin), "HOME_TOOL": str(home_bin),
                     "BUN": str(shims / "bun"), "NODE": str(shims / "node")}
    if scopes:
        if not check("verify Home.engine", [str(home_bin), "eval",
                     'if (Home.engine !== "zig-js") throw new Error("wrong engine"); console.log("ECOSYSTEM HOME ENGINE zig-js");'],
                     candidate, lane="engine"):
            return result
        # Frozen installs when a lockfile exists; no registry-driven lifecycle hooks.
        install_roots = dependency_roots(candidate, scopes)
        result["dependency_roots"] = install_roots
        for directory in sorted(install_roots):
            location = candidate / directory
            frozen = any((location / filename).exists() for filename in ("bun.lock", "bun.lockb", "package-lock.json", "yarn.lock", "pnpm-lock.yaml"))
            check(f"{directory}: dependencies", [str(args.bun), str(ROOT / "scripts" / "dependencies.mjs"), str(candidate), *(["--frozen-lockfile"] if frozen else [])],
                  location, lane="setup")

        for scope in scopes:
            location = candidate / scope["directory"]
            scope_env = script_environment(candidate_env, location, candidate, shims)
            for label, command in scope["scripts"].items():
                check(f"{scope['directory']}: {label}", ["/bin/sh", "-c", command], location,
                      scope_env, requires_engine=True)
            for entry in scope["entries"]:
                check(f"{scope['directory']}: module initialization {entry}",
                      [str(shims / "bun"), entry], location, scope_env, requires_engine=True)
            # CLI entry loading with --help must exit, rather than leave a server running.
            for binary, entry in scope["bins"].items():
                check(f"{scope['directory']}: CLI {binary} --help",
                      [str(shims / "bun"), entry, "--help"], location, scope_env, requires_engine=True)

        native_checks()
        if args.reference:
            # Candidate artifacts are no longer needed. Avoid keeping two
            # trees, build caches and dependency installations on a small runner.
            shutil.rmtree(candidate)
            shutil.rmtree(bun_cache, ignore_errors=True)
            reference = work / "reference"
            if clone(reference):
                for directory in sorted(install_roots):
                    location = reference / directory
                    frozen = any((location / filename).exists() for filename in ("bun.lock", "bun.lockb", "package-lock.json", "yarn.lock", "pnpm-lock.yaml"))
                    check(f"{directory}: reference dependencies", [str(args.bun), str(ROOT / "scripts" / "dependencies.mjs"), str(reference), *(["--frozen-lockfile"] if frozen else [])],
                          location, lane="reference-setup")
                for scope in scopes:
                    location = reference / scope["directory"]
                    scope_env = script_environment(env, location, reference)
                    for label, command in scope["scripts"].items():
                        check(f"{scope['directory']}: {label}", ["/bin/sh", "-c", command],
                              location, scope_env, lane="reference")
    else:
        native_checks()
    if not scopes and not has_native_build:
        # Non-executable repos are retained in the coverage report, outside runtime passes.
        executable = any(Path(p).suffix in (".ts", ".js", ".tsx", ".jsx", ".mjs", ".cjs", ".zig")
                         and not EXCLUDED_PARTS.intersection(Path(p).parts) for p in files)
        result["checks"].append({"label": "coverage", "lane": "coverage",
                                  "status": "unsupported" if executable else "not-applicable",
                                  "reason": "No recognized package or native Zig build entry point" if executable
                                  else "No tracked JavaScript/TypeScript/Zig executable consumer"})
    return result


def planned_package_checks(result, args):
    """Known commands from the frozen manifests, without executing or probing."""
    work = args.work / result["repository"].replace("/", "--")
    for scope in result.get("scopes", []):
        directory = scope["directory"]
        for label, command in scope.get("scripts", {}).items():
            for lane, tree in (("candidate", "candidate"), ("reference", "reference")):
                if lane == "reference" and not getattr(args, "reference", False):
                    continue
                yield {"label": f"{directory}: {label}", "lane": lane,
                       "command": ["/bin/sh", "-c", command], "cwd": str(work / tree / directory)}
        for entry in scope.get("entries", []):
            yield {"label": f"{directory}: module initialization {entry}", "lane": "candidate",
                   "command": [str(work / "shims/bun"), entry],
                   "cwd": str(work / "candidate" / directory)}
        for binary, entry in scope.get("bins", {}).items():
            yield {"label": f"{directory}: CLI {binary} --help", "lane": "candidate",
                   "command": [str(work / "shims/bun"), entry, "--help"],
                   "cwd": str(work / "candidate" / directory)}


def retain_unfinished_checks(result, args, error):
    # A command can finish execution but fail while parsing its event evidence.
    # Such an attempted check is failed/unknown, never reported as not started.
    def boundary(check):
        return (check.get("lane"), check["label"],
                json.dumps(check.get("command", []), sort_keys=True, default=str), check.get("cwd"))
    boundaries = {boundary(c) for c in result["checks"]}
    for attempted in result.pop("_attempted_checks", []):
        if boundary(attempted) in boundaries:
            continue
        check = {key: value for key, value in attempted.items() if key not in ("log", "events_log")}
        check.update(status="failed", reason=f"command evidence was interrupted: {error!r}")
        for key in ("log", "events_log"):
            filename = attempted.get(key)
            if filename and (args.output / result["repository"].replace("/", "--") / filename).is_file():
                check[key] = filename
        result["checks"].append(check)
        boundaries.add(boundary(check))
    represented = {(c.get("lane"), c["label"]) for c in result["checks"]}
    reason = (f"repository aborted after orchestration failure; command not started: {error!r}" if error
              else "repository setup did not finish; command not started")
    for planned in planned_package_checks(result, args):
        key = (planned["lane"], planned["label"])
        if key in represented:
            continue
        result["checks"].append({**planned, "status": "not-run", "reason": reason, "engine_invocations": 0})
        represented.add(key)


def run_and_save(repo, args, config):
    validate_repository(repo)
    home_sha = resolved_home_sha(args)
    result = {"repository": repo["full_name"], "sha": repo["sha"], "home_sha": home_sha, "engine_sha": home_sha,
              "checks": [], "scopes": [], "omitted_manifests": []}
    failure = None
    try:
        run_repository(repo, args, config, result)
    except Exception as error:
        failure = error
        # Preserve completed command evidence when a later command exhausts disk
        # space or fails in orchestration. The exception remains a red check.
        result["checks"].append({"label": "orchestrator", "lane": "orchestrator",
                                 "status": "failed", "reason": repr(error)})
    finally:
        # Free this consumer's files BEFORE writing JSON, including on ENOSPC.
        shutil.rmtree(args.work / repo["full_name"].replace("/", "--"), ignore_errors=True)
    retain_unfinished_checks(result, args, failure)
    result["failed"] = is_failure(result)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / (repo["full_name"].replace("/", "--") + ".json")).write_text(json.dumps(result, indent=2) + "\n")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repositories", required=True, help="JSON array from the frozen inventory")
    parser.add_argument("--home-sha", "--engine-sha", dest="home_sha", required=True)
    parser.add_argument("--home-bin", "--home-tool", dest="home_bin", type=Path, required=True)
    parser.add_argument("--engine-root", type=Path, required=True)
    parser.add_argument("--bun", type=Path, default=Path(shutil.which("bun") or "/missing-bun"))
    parser.add_argument("--work", type=Path, default=ROOT / ".work")
    parser.add_argument("--output", type=Path, default=ROOT / "results")
    parser.add_argument("--reference", action="store_true")
    parser.add_argument("--memory-limit-mb", type=int, default=0,
                        help="Optional lower per-command RSS cap in MiB (cannot exceed config.json limit)")
    args = parser.parse_args()
    if not SHA.fullmatch(args.home_sha):
        parser.error("--home-sha must be an immutable 40-character commit SHA")
    for key in ("work", "output", "home_bin", "engine_root", "bun"):
        setattr(args, key, getattr(args, key).resolve())
    args.engine_sha = args.home_sha
    args.home_tool = args.home_bin
    config = json.loads((ROOT / "config.json").read_text())
    if args.memory_limit_mb:
        if args.memory_limit_mb <= 0 or args.memory_limit_mb > config.get("command_memory_limit_mb", 3072):
            parser.error("--memory-limit-mb must be between 1 and config command_memory_limit_mb")
        config["command_memory_limit_mb"] = args.memory_limit_mb
    repositories = json.loads(args.repositories)
    if not repositories:
        parser.error("Refusing to run zero repositories")
    failed = False
    for repo in repositories:
        result = run_and_save(repo, args, config)
        failed |= result["failed"]
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
