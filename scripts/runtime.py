#!/usr/bin/env python3
"""Route package JS/TS commands to Home; unsupported host commands fail closed.

Installed as bun/node/npm/pnpm/yarn/npx/bunx in a private PATH directory.
Dependency installation uses a separately captured Bun path before these shims.
"""
import json
import os
import re
from pathlib import Path
import subprocess
import sys

UNSUPPORTED = 78
JS_EXTENSIONS = {".js", ".cjs", ".mjs", ".ts", ".tsx", ".jsx", ".mts", ".cts"}
DIRECT_JS_EXTENSIONS = {".js", ".cjs", ".mjs", ".ts", ".tsx", ".mts", ".cts"}
FORWARDED_RUNTIME_FLAGS = {
    "--smol",
    "--no-warnings",
    "--expose-gc",
    "--no-deprecation",
    "--experimental-vm-modules",
}
TEST_VALUE_FLAGS = {
    "-t",
    "--test-name-pattern",
    "--grep",
    "--timeout",
    "--rerun-each",
    "--reporter",
    "--reporter-outfile",
    "--outcome-file",
}
UNSUPPORTED_TEST_FLAGS = {
    "--watch",
    "-w",
    "--update-snapshots",
    "-u",
    "--coverage",
    "--help",
    "-h",
}


def home_executable():
    return os.environ.get("HOME_BIN") or os.environ["HOME_TOOL"]


def event(kind, **details):
    if path := os.environ.get("ECOSYSTEM_EVENTS"):
        with open(path, "a") as stream:
            stream.write(json.dumps({"kind": kind, **details}) + "\n")


def blocked(message):
    event("unsupported", reason=message)
    print("ECOSYSTEM UNSUPPORTED: " + message, file=sys.stderr)
    return UNSUPPORTED


def package_root(cwd):
    for directory in [cwd, *cwd.parents]:
        if (directory / "package.json").is_file() or (directory / "pantry.json").is_file():
            return directory
    return cwd


def find_binary(name, cwd):
    if "/" in name or Path(name).suffix in JS_EXTENSIONS:
        path = cwd / name
        if path.is_file():
            return path.resolve()
    for directory in [cwd, *cwd.parents]:
        path = directory / "node_modules" / ".bin" / name
        if path.is_file():
            return path.resolve()
        # bunx/npx accept package names, which need not equal the executable
        # name (e.g. @stacksjs/stx ships the stx bin). Use only an actually
        # installed manifest and entry; never download or fall back to Bun.
        if re.fullmatch(r"(?:@[A-Za-z0-9_.~-]+/)?[A-Za-z0-9_.~-]+", name) and name not in (".", ".."):
            package = directory / "node_modules" / name
            try:
                data = json.loads((package / "package.json").read_text())
            except (OSError, ValueError):
                continue
            if not isinstance(data, dict) or data.get("name") != name:
                continue
            bins = data.get("bin")
            target = bins if isinstance(bins, str) else None
            if isinstance(bins, dict):
                target = bins.get(name.rsplit("/", 1)[-1])
                if target is None and len(bins) == 1:
                    target = next(iter(bins.values()))
            if isinstance(target, str) and (package / target).is_file():
                return (package / target).resolve()
    return None


def build_runtime_flags(conditions=(), runtime_flags=()):
    return [*("--conditions=" + condition for condition in conditions), *runtime_flags]


def run_file(path, arguments, conditions=(), runtime_flags=()):
    if path.suffix not in JS_EXTENSIONS:
        first = path.open(errors="replace").readline()
        if "node" not in first and "bun" not in first:
            return blocked(f"Cannot execute non-JS package binary through Home: {path}")
    event("home", file=str(path), arguments=arguments, conditions=list(conditions))
    flags = build_runtime_flags(conditions, runtime_flags)
    exe = home_executable()
    # Direct `home <script.js|ts>` enters the full Node/Bun runtime profile
    # (node:http/https/tls/http2, fetch, Bun.Transpiler compat); `home run`
    # uses the slim tool profile. Keep `home run` for extensionless shebang
    # package binaries (which main.zig does not dispatch by extension).
    if path.suffix in DIRECT_JS_EXTENSIONS:
        os.execv(exe, [exe, *flags, str(path), *arguments])
    os.execv(exe, [exe, *flags, "run", str(path), *arguments])


def run_home_tsc(arguments, conditions=(), runtime_flags=()):
    if conditions or runtime_flags:
        return blocked("Runtime flags/conditions on native home tsc are unsupported; flags were not discarded")
    event("home", subcommand="tsc", arguments=list(arguments))
    exe = home_executable()
    os.execv(exe, [exe, "tsc", *arguments])


def run_home_build(arguments, conditions=(), runtime_flags=()):
    """Run `bun build` through Home's native bundler; it rejects flags it lacks."""
    if runtime_flags:
        return blocked("Runtime flags on native home build are unsupported; flags were not discarded")
    forwarded = [part for condition in conditions for part in ("--conditions", condition)]
    event("home", subcommand="build", arguments=[*arguments, *forwarded])
    exe = home_executable()
    os.execv(exe, [exe, "build", *arguments, *forwarded])


TEST_FILE_SUFFIXES = (
    ".test.ts",
    ".test.tsx",
    ".test.js",
    ".test.jsx",
    ".test.mts",
    ".test.mjs",
    ".spec.ts",
    ".spec.tsx",
    ".spec.js",
    ".spec.jsx",
    ".spec.mts",
    ".spec.mjs",
)
TEST_SKIP_DIRS = {"node_modules", ".git", "dist", "vendor", "vendored", "fixtures", "__fixtures__", "test-fixtures"}


def discover_test_files(target_dir):
    found = []
    for root, dirs, files in os.walk(target_dir):
        dirs[:] = sorted(d for d in dirs if d not in TEST_SKIP_DIRS)
        for name in sorted(files):
            if name.endswith(TEST_FILE_SUFFIXES):
                found.append(str(Path(root, name).resolve()))
    return found


def run_home_test(arguments, conditions=(), runtime_flags=()):
    targets = []
    test_flags = []
    extra_conditions = list(conditions)
    pass_with_no_tests = False
    index = 0
    while index < len(arguments):
        arg = arguments[index]
        if arg == "--cwd" or arg.startswith("--cwd="):
            if arg == "--cwd":
                if index + 1 >= len(arguments):
                    return blocked("Missing directory for test --cwd")
                directory = arguments[index + 1]
                index += 2
            else:
                directory = arg.split("=", 1)[1]
                index += 1
            if not directory or not Path(directory).is_dir():
                return blocked(f"Test --cwd directory not found: {directory}")
            os.chdir(directory)
            continue
        if arg == "--conditions" or arg.startswith("--conditions="):
            if arg == "--conditions":
                if index + 1 >= len(arguments):
                    return blocked("Missing value for test --conditions")
                cond_val = arguments[index + 1]
                index += 2
            else:
                cond_val = arg.split("=", 1)[1]
                index += 1
            if not cond_val:
                return blocked("Empty value for test --conditions")
            extra_conditions.append(cond_val)
            continue
        if arg in ("--preload", "-r", "--require") or arg.startswith(("--preload=", "--require=")):
            if arg in ("--preload", "-r", "--require"):
                if index + 1 >= len(arguments):
                    return blocked(f"Missing value for test flag: {arg}")
                preload_val = arguments[index + 1]
                index += 2
            else:
                preload_val = arg.split("=", 1)[1]
                index += 1
            if not preload_val:
                return blocked(f"Empty value for test flag: {arg}")
            test_flags.extend(["--preload", preload_val])
            continue
        if arg in UNSUPPORTED_TEST_FLAGS or arg.startswith(("--bun-corpus", "--coverage=")):
            return blocked(f"Unsupported test flag: {arg}")
        if arg in TEST_VALUE_FLAGS:
            if index + 1 >= len(arguments):
                return blocked(f"Missing value for test flag: {arg}")
            test_flags.extend([arg, arguments[index + 1]])
            index += 2
            continue
        if arg in ("--bail", "-b", "--only-failures", "--todo", "--pass-with-no-tests") or arg.startswith((
            "--test-name-pattern=",
            "--grep=",
            "--timeout=",
            "--rerun-each=",
            "--reporter=",
            "--reporter-outfile=",
            "--outcome-file=",
        )):
            if arg == "--pass-with-no-tests":
                pass_with_no_tests = True
            test_flags.append(arg)
            index += 1
            continue
        if arg.startswith("-"):
            return blocked(f"Unsupported test flag: {arg}")
        if arg.endswith(".hm"):
            return blocked(f"Cannot route Home language test through JS/TS test runner: {arg}")
        targets.append(arg)
        index += 1
    if not targets:
        targets = ["."]
    expanded_targets = []
    for target in targets:
        candidate = Path(target)
        if candidate.is_dir():
            expanded_targets.extend(discover_test_files(candidate))
        else:
            expanded_targets.append(target)
    if not expanded_targets:
        if pass_with_no_tests:
            expanded_targets = ["."]
        else:
            print("ECOSYSTEM TEST: No JS/TS test files found for targets: " + ", ".join(targets), file=sys.stderr)
            return 1
    final_args = [*expanded_targets, *test_flags]
    event("home", subcommand="test", arguments=final_args, conditions=extra_conditions)
    flags = build_runtime_flags(extra_conditions, runtime_flags)
    exe = home_executable()
    os.execv(exe, [exe, *flags, "test", *final_args])


def has_workspace_filter_flag(args):
    for arg in args:
        if arg == "--":
            return False
        if arg in ("--filter", "-F", "--workspaces") or arg.startswith("--filter="):
            return True
        if not arg.startswith("-"):
            return False
    return False


def run_workspace_filter(arguments, conditions=(), runtime_flags=()):
    if conditions:
        return blocked("Runtime --conditions on workspace --filter scripts is unsupported; conditions were not discarded")
    script_name = None
    index = 0
    while index < len(arguments):
        arg = arguments[index]
        if script_name is not None:
            break
        if arg == "--":
            if index + 1 < len(arguments):
                script_name = arguments[index + 1]
            break
        if arg in ("--filter", "-F", "--cwd"):
            if index + 1 >= len(arguments):
                return blocked(f"Missing value for workspace flag: {arg}")
            index += 2
            continue
        if arg in ("--workspaces", "--if-present") or arg.startswith(("--filter=", "--cwd=")):
            index += 1
            continue
        if arg.startswith("-"):
            return blocked(f"Unsupported workspace filter flag: {arg}")
        script_name = arg
        index += 1
    if not script_name:
        return blocked("Missing script name for workspace --filter")
    event("home", subcommand="run", workspace_filter=True, arguments=list(arguments))
    flags = build_runtime_flags((), runtime_flags)
    exe = home_executable()
    os.execv(exe, [exe, *flags, "run", *arguments])


def run_eval(code, print_result=False, conditions=(), runtime_flags=()):
    event("home", eval=True, print=print_result, conditions=list(conditions))
    flags = build_runtime_flags(conditions, runtime_flags)
    exe = home_executable()
    argv = [exe, *flags, "eval", code]
    if print_result:
        argv.append("--print")
    os.execv(exe, argv)


def run_script(name, arguments, cwd, conditions=(), runtime_flags=()):
    root = package_root(cwd)
    pkg_path = root / "package.json"
    pantry_path = root / "pantry.json"
    path = pkg_path if pkg_path.is_file() else pantry_path
    manifest = json.loads(path.read_text()) if path.is_file() else {}
    command = manifest.get("scripts", {}).get(name)
    if not command:
        binary = find_binary(name, cwd)
        if binary:
            return run_file(binary, arguments, conditions, runtime_flags) if runtime_flags else run_file(binary, arguments, conditions)
        if name == "tsc":
            return run_home_tsc(arguments, conditions, runtime_flags)
        return blocked(f"No script or installed binary: {name}")
    if conditions:
        return blocked("Runtime --conditions on shell package scripts is unsupported; conditions were not discarded")
    if runtime_flags:
        return blocked("Runtime flags on shell package scripts are unsupported; flags were not discarded")
    depth = int(os.environ.get("ECOSYSTEM_SCRIPT_DEPTH", "0"))
    if depth >= 24:
        return blocked("Package script recursion exceeded 24 calls")
    env = {**os.environ, "ECOSYSTEM_SCRIPT_DEPTH": str(depth + 1)}
    # Arguments are positional shell parameters; never concatenate untrusted text.
    # With no arguments, preserve syntax and the last command's exit status:
    # an appended empty "$@" can break a subshell or mask failure after ';'.
    shell_command = command + ' "$@"' if arguments else command
    return subprocess.call(["/bin/sh", "-c", shell_command, "ecosystem-script", *arguments], cwd=root, env=env)


def main(argv=None, program=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    program = program or Path(sys.argv[0]).name
    cwd = Path.cwd()
    conditions = []
    runtime_flags = []
    while argv:
        flag = argv[0]
        if flag in ("--bun", "--silent"):
            argv.pop(0)
        elif flag == "--conditions" or flag.startswith("--conditions="):
            if program not in ("bun", "node", "nodejs"):
                return blocked(f"Unsupported runtime flag: {program} --conditions")
            argv.pop(0)
            if flag == "--conditions":
                if not argv:
                    return blocked("Missing value for --conditions")
                conditions.append(argv.pop(0))
            else:
                conditions.append(flag.split("=", 1)[1])
        elif flag in FORWARDED_RUNTIME_FLAGS:
            if program not in ("bun", "node", "nodejs"):
                return blocked(f"Unsupported runtime flag: {program} {flag}")
            runtime_flags.append(argv.pop(0))
        elif flag == "--max-old-space-size" or flag.startswith("--max-old-space-size="):
            if program not in ("bun", "node", "nodejs"):
                return blocked(f"Unsupported runtime flag: {program} --max-old-space-size")
            argv.pop(0)
            if flag == "--max-old-space-size":
                if not argv:
                    return blocked("Missing value for --max-old-space-size")
                runtime_flags.append("--max-old-space-size=" + argv.pop(0))
            else:
                runtime_flags.append(flag)
        elif flag == "--cwd" or flag.startswith("--cwd="):
            if flag == "--cwd":
                if len(argv) < 3:
                    return blocked("Missing directory or command for --cwd")
                directory = argv[1]
                del argv[:2]
            else:
                if len(argv) < 2:
                    return blocked("Missing directory or command for --cwd")
                directory = flag.split("=", 1)[1]
                argv.pop(0)
            os.chdir(directory)
            cwd = Path.cwd()
        else:
            break
    if not argv:
        return blocked(f"Interactive {program} is unavailable")
    command, *rest = argv
    if program in ("npm", "pnpm", "yarn"):
        if command in ("run", "run-script") and rest:
            return run_script(rest[0], rest[1:], cwd, conditions, runtime_flags)
        if command in ("test", "build", "typecheck", "smoke"):
            return run_script(command, rest, cwd, conditions, runtime_flags)
        return blocked(f"{program} {command} requires a package-manager host adapter")
    if program in ("bunx", "npx") or command == "x":
        args = argv if program in ("bunx", "npx") else rest
        args = [arg for arg in args if arg not in ("--bun", "--no-install")]
        if not args:
            return blocked("No installed package binary specified")
        binary = find_binary(args[0], cwd)
        if binary:
            return run_file(binary, args[1:], conditions, runtime_flags) if runtime_flags else run_file(binary, args[1:], conditions)
        if args[0] == "tsc":
            return run_home_tsc(args[1:], conditions, runtime_flags)
        return blocked(f"Package binary not installed: {args[0]}")
    if command in ("--version", "-v") and not rest and program in ("bun", "node", "nodejs"):
        # Does not count as JS execution on its own (kind != "home").
        event("home-meta", flag=command)
        exe = home_executable()
        os.execv(exe, [exe, "--version"])
    if command in ("-e", "--eval", "-p", "--print"):
        if not rest:
            return blocked(f"Missing code argument for {command}")
        return run_eval(rest[0], print_result=command in ("-p", "--print"),
                        conditions=conditions, runtime_flags=runtime_flags)
    if program == "bun" and (command in ("--filter", "-F", "--workspaces") or command.startswith("--filter=")):
        return run_workspace_filter([command, *rest], conditions, runtime_flags)
    if command == "run" and rest:
        if program == "bun" and has_workspace_filter_flag(rest):
            return run_workspace_filter(rest, conditions, runtime_flags)
        while rest:
            flag = rest[0]
            if flag in ("--bun", "--silent"):
                rest.pop(0)
            elif flag == "--cwd" or flag.startswith("--cwd="):
                if flag == "--cwd":
                    if len(rest) < 3:
                        return blocked("Missing directory or script for run --cwd")
                    directory = rest[1]
                    del rest[:2]
                else:
                    if len(rest) < 2:
                        return blocked("Missing directory or script for run --cwd")
                    directory = flag.split("=", 1)[1]
                    rest.pop(0)
                if not directory or not Path(directory).is_dir():
                    return blocked(f"Run --cwd directory not found: {directory}")
                os.chdir(directory)
                cwd = Path.cwd()
            else:
                break
        if not rest:
            return blocked("Missing script name for run")
        if program == "bun" and has_workspace_filter_flag(rest):
            return run_workspace_filter(rest, conditions, runtime_flags)
        return run_script(rest[0], rest[1:], cwd, conditions, runtime_flags)
    if (command == "test" and program == "bun") or (command == "--test" and program in ("node", "nodejs")):
        return run_home_test(rest, conditions, runtime_flags)
    if command == "build" and program == "bun":
        return run_home_build(rest, conditions, runtime_flags)
    if command in ("build", "install", "i", "add", "update", "exec", "create"):
        return blocked(f"{program} {command} requires a host API absent from Home's runtime shim")
    if command.startswith("-"):
        return blocked(f"Unsupported runtime flag: {program} {command}")
    binary = find_binary(command, cwd)
    if binary:
        return run_file(binary, rest, conditions, runtime_flags) if runtime_flags else run_file(binary, rest, conditions)
    if program == "bun":
        return run_script(command, rest, cwd, conditions, runtime_flags)
    return blocked(f"JS entry point not found: {command}")


if __name__ == "__main__":
    sys.exit(main())
