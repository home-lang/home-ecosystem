#!/usr/bin/env python3
"""Build or verify a clean unified Home binary and run focused local ecosystem triage.

Keeps candidate checkouts, reference Bun checkouts, and runtime builds isolated
under .work/ so developer worktrees are never modified. Always records immutable
provenance and platform metadata; local Darwin runs are local triage evidence,
separate from Linux CI qualification.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import analyze
from discover import SHA
import report as report_mod


def run_cmd(argv, cwd=None, env=None, check=True):
    print(f"$ {' '.join(map(str, argv))}", flush=True)
    return subprocess.run(argv, cwd=cwd, env=env, check=check)


def zig_version_of(binary):
    try:
        out = subprocess.check_output([str(binary), "version"], text=True, stderr=subprocess.DEVNULL)
        return out.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def find_zig(expected_version, explicit=None):
    candidates = []
    if explicit:
        candidates.append(Path(explicit))
    which_zig = shutil.which("zig")
    if which_zig:
        candidates.append(Path(which_zig))
    candidates.extend([
        Path.home() / ".local/bin/zig",
        ROOT.parent / "home/pantry/.bin/zig",
        ROOT.parent / "home/.pantry-zig-018/pantry/.bin/zig",
    ])
    seen = set()
    for path in candidates:
        resolved = path.expanduser().resolve()
        if not resolved.exists() or str(resolved) in seen:
            continue
        seen.add(str(resolved))
        ver = zig_version_of(resolved)
        if ver == expected_version:
            return resolved, ver
    if explicit and Path(explicit).expanduser().exists():
        resolved = Path(explicit).expanduser().resolve()
        return resolved, zig_version_of(resolved)
    return None, None


def clone_exact_sha(repo, sha, dest):
    if (dest / ".git").exists():
        head = subprocess.check_output(["git", "-C", str(dest), "rev-parse", "HEAD"], text=True).strip()
        if head == sha:
            return
        shutil.rmtree(dest)
    dest.mkdir(parents=True, exist_ok=True)
    run_cmd(["git", "init", "--quiet"], cwd=dest)
    run_cmd(["git", "-c", "credential.helper=", "fetch", "--depth=1",
             f"https://github.com/{repo}.git", sha], cwd=dest)
    run_cmd(["git", "checkout", "--quiet", "--detach", "FETCH_HEAD"], cwd=dest)


def clear_zig_caches(directory):
    """Remove local .zig-cache directories inside a build/work tree."""
    root = Path(directory)
    if not root.exists():
        return
    for cache in root.rglob(".zig-cache"):
        if cache.is_dir():
            shutil.rmtree(cache, ignore_errors=True)


def ensure_local_runtime(config, home_sha, runtime_dir, zig_home=None, zig_engine=None, jobs=2, keep_sources=False):
    home_bin = runtime_dir / "home"
    archive = runtime_dir / "engine/zig-out/lib/libzig-js.a"
    prov_path = runtime_dir / "provenance.json"
    if home_bin.is_file() and archive.is_file() and prov_path.is_file():
        prov = json.loads(prov_path.read_text())
        if (
            prov.get("home_sha") == home_sha
            and prov.get("zig_js_ref") == config["zig_js_ref"]
            and prov.get("zig_tls_ref") == config.get("zig_tls_ref")
        ):
            print(f"Reusing verified local runtime in {runtime_dir}", flush=True)
            return home_bin, runtime_dir / "engine"

    z_engine, z_engine_ver = find_zig(config["zig_js_zig_version"], zig_engine)
    if not z_engine or z_engine_ver != config["zig_js_zig_version"]:
        raise RuntimeError(
            f"Required Zig {config['zig_js_zig_version']} for zig-js not found "
            f"(found: {z_engine} / {z_engine_ver}). Pass --zig-engine."
        )
    z_home, z_home_ver = find_zig(config["zig_version"], zig_home)
    if not z_home or z_home_ver != config["zig_version"]:
        raise RuntimeError(
            f"Required Zig {config['zig_version']} for Home not found "
            f"(found: {z_home} / {z_home_ver}). Pass --zig-home."
        )

    src_root = runtime_dir / "src"
    engine_src = runtime_dir.parent / f"engine-{config['zig_js_ref'][:10]}"
    tls_ref = config.get("zig_tls_ref")
    tls_repo = config.get("zig_tls_repository")
    tls_src = runtime_dir.parent / f"zig-tls-{tls_ref[:10]}" if tls_ref and tls_repo else None
    home_src = src_root / "home"
    optimize = config["runtime_optimize"]
    try:
        clone_exact_sha(config["zig_js_repository"], config["zig_js_ref"], engine_src)
        if tls_src is not None:
            clone_exact_sha(tls_repo, tls_ref, tls_src)
        clone_exact_sha(config["home_repository"], home_sha, home_src)

        built_archive = engine_src / "zig-out/lib/libzig-js.a"
        if not built_archive.is_file():
            run_cmd([str(z_engine), "build", "home-tool-bootstrap", "-Dcpu=baseline", f"-Doptimize={optimize}", f"-j{jobs}"], cwd=engine_src)
            clear_zig_caches(engine_src)
        if not built_archive.is_file():
            raise RuntimeError(f"Expected zig-js archive missing: {built_archive}")

        home_build_env = os.environ.copy()
        if tls_src is not None:
            home_build_env["HOME_ZIG_TLS_ROOT"] = str(tls_src.resolve())
        run_cmd([
            str(z_home), "build", "home",
            "-Dcpu=baseline", f"-Doptimize={optimize}",
            "-Denable_jsc=false", "-Dtool-js-engine=zig-js",
            f"-Dzig-js-root={engine_src.resolve()}", f"-j{jobs}",
        ], cwd=home_src, env=home_build_env)
        built_home = home_src / "zig-out/bin/home"
        if not built_home.is_file():
            raise RuntimeError(f"Expected Home binary missing: {built_home}")

        # Verify engine identity and tsc version before packaging.
        run_cmd([
            str(built_home), "eval",
            'if (Home.engine !== "zig-js") throw new Error("Wrong engine"); console.log("ECOSYSTEM HOME ENGINE zig-js");',
        ], cwd=home_src)
        run_cmd([str(built_home), "tsc", "--version"], cwd=home_src)

        archive.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(built_home, home_bin)
        shutil.copy2(built_archive, archive)
        suite_ref = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()
        provenance = {
            "home_sha": home_sha,
            "suite_ref": suite_ref,
            "home_repository": config["home_repository"],
            "zig_js_repository": config["zig_js_repository"],
            "zig_js_ref": config["zig_js_ref"],
            **(
                {"zig_tls_repository": tls_repo, "zig_tls_ref": tls_ref}
                if tls_src is not None
                else {}
            ),
            "zig_version": z_home_ver,
            "zig_js_zig_version": z_engine_ver,
            "build_cpu": "baseline",
            "build_optimize": optimize,
            "platform": f"{platform.system().lower()}-{platform.machine().lower()}",
            "local_run": True,
            "sha256": {
                "home": hashlib.sha256(home_bin.read_bytes()).hexdigest(),
                "engine/zig-out/lib/libzig-js.a": hashlib.sha256(archive.read_bytes()).hexdigest(),
            },
        }
        prov_path.write_text(json.dumps(provenance, indent=2) + "\n")
    finally:
        # Always clear .zig-cache and temporary source trees so local builds stay small.
        clear_zig_caches(engine_src)
        clear_zig_caches(src_root)
        if not keep_sources:
            shutil.rmtree(src_root, ignore_errors=True)
    return home_bin, runtime_dir / "engine"


def select_repositories(inventory, repo_arg, priorities):
    by_name = {r["full_name"]: r for r in inventory["selected"]}
    requested = [x.strip() for x in repo_arg.split(",") if x.strip()] if repo_arg else list(priorities)
    missing = [name for name in requested if name not in by_name]
    if missing:
        raise ValueError("Repositories not in inventory.json: " + ", ".join(missing))
    return [by_name[name] for name in dict.fromkeys(requested)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repos", default="", help="Comma-separated repositories (defaults to config priority_repositories)")
    parser.add_argument("--home-sha", default="", help="Exact 40-char home-lang/home SHA (defaults to remote main)")
    parser.add_argument("--home-bin", type=Path, help="Optional prebuilt unified home binary")
    parser.add_argument("--engine-root", type=Path, help="Optional engine root when --home-bin is set")
    parser.add_argument("--zig-home", type=Path, help="Path to Zig compiler matching config.json zig_version")
    parser.add_argument("--zig-engine", type=Path, help="Path to Zig compiler matching config.json zig_js_zig_version")
    parser.add_argument("--inventory", type=Path, default=ROOT / "inventory.json")
    parser.add_argument("--baseline", type=Path, default=ROOT / "site/data/bootstrap.json")
    parser.add_argument("--output", type=Path, help="Output directory (defaults to .work/local-results/<stamp>)")
    parser.add_argument("--no-reference", action="store_true", help="Skip separate reference Bun lane")
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--memory-limit-mb", type=int, default=1024,
                        help="Local per-command RSS cap in MiB (default 1024; never exceeds config.json cap)")
    parser.add_argument("--clean", action="store_true", help="Clear .zig-cache, temporary build trees, and old local results, then exit")
    args = parser.parse_args()

    if args.clean:
        clear_zig_caches(ROOT / ".work")
        shutil.rmtree(ROOT / ".work/local-results", ignore_errors=True)
        for src in (ROOT / ".work/local-runtime").glob("*/src"):
            shutil.rmtree(src, ignore_errors=True)
        print("Cleared .zig-cache, temporary build trees, and local results under .work/")
        return

    config = json.loads((ROOT / "config.json").read_text())
    inventory = json.loads(args.inventory.read_text())
    selected = select_repositories(inventory, args.repos, config.get("priority_repositories", []))

    home_sha = args.home_sha.strip()
    if not home_sha:
        home_sha = subprocess.check_output(
            ["gh", "api", f"repos/{config['home_repository']}/commits/main", "--jq", ".sha"],
            text=True,
        ).strip()
    if not SHA.fullmatch(home_sha):
        parser.error("--home-sha must be a 40-character commit SHA")

    if args.home_bin:
        home_bin = args.home_bin.resolve()
        engine_root = (args.engine_root or home_bin.parent / "engine").resolve()
    else:
        runtime_dir = ROOT / ".work/local-runtime" / home_sha[:10]
        home_bin, engine_root = ensure_local_runtime(
            config, home_sha, runtime_dir, args.zig_home, args.zig_engine, jobs=args.jobs
        )

    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_dir = (args.output or (ROOT / ".work/local-results" / f"{stamp}-{home_sha[:8]}")).resolve()
    work_dir = out_dir / "work"
    results_dir = out_dir / "results"
    out_dir.mkdir(parents=True, exist_ok=True)

    focused_inventory = {
        **inventory,
        "focus": [r["full_name"] for r in selected],
        "full_selected_count": len(inventory["selected"]),
        "selected": selected,
    }
    inv_path = results_dir / "inventory.json"
    inv_path.parent.mkdir(parents=True, exist_ok=True)
    inv_path.write_text(json.dumps(focused_inventory, indent=2) + "\n")

    run_argv = [
        sys.executable, str(ROOT / "scripts/run.py"),
        "--repositories", json.dumps(selected),
        "--home-sha", home_sha,
        "--home-bin", str(home_bin),
        "--engine-root", str(engine_root),
        "--work", str(work_dir),
        "--output", str(results_dir),
        "--memory-limit-mb", str(min(args.memory_limit_mb, config.get("command_memory_limit_mb", 3072))),
    ]
    if not args.no_reference:
        run_argv.append("--reference")
    try:
        run_cmd(run_argv, check=False)
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)

    summary = report_mod.summarize(focused_inventory, results_dir, home_sha)
    report_dir = out_dir / "report"
    report_dir.mkdir(parents=True, exist_ok=True)
    (report_dir / "report.json").write_text(json.dumps(summary, indent=2) + "\n")
    (report_dir / "report.md").write_text(report_mod.markdown(summary, focused_inventory))

    analysis = analyze.analyze_records(summary["results"])
    md_parts = [
        f"# Local Ecosystem Triage ({platform.system()} {platform.machine()})",
        "",
        f"- Home commit: `{home_sha}`",
        f"- Repositories: {', '.join(r['full_name'] for r in selected)}",
        f"- Note: Local triage evidence only (not Linux CI qualification).",
        "",
        analyze.format_analysis_markdown(analysis),
    ]
    triage_payload = {"home_sha": home_sha, "platform": f"{platform.system()}-{platform.machine()}",
                      "report": {k: v for k, v in summary.items() if k != "results"},
                      "analysis": analysis}
    if args.baseline.is_file():
        baseline_records = [
            r for r in analyze._load_records(args.baseline)
            if (r.get("name") or r.get("repository")) in {s["full_name"] for s in selected}
        ]
        diff = analyze.diff_runs(baseline_records, summary["results"])
        triage_payload["diff_vs_baseline"] = diff
        md_parts.append(analyze.format_diff_markdown(diff))

    (out_dir / "triage-summary.json").write_text(json.dumps(triage_payload, indent=2) + "\n")
    triage_md = "\n".join(md_parts)
    (out_dir / "triage-summary.md").write_text(triage_md)
    print("\n" + triage_md, flush=True)
    print(f"Saved full local artifacts to {out_dir}")


if __name__ == "__main__":
    main()
