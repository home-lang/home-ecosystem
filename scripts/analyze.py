#!/usr/bin/env python3
"""Classify Home ecosystem failures, compute Bun-vs-Home parity, and diff runs.

Operates on both full report.json outputs (with optional raw command logs) and
compact dashboard snapshot/bootstrap records. Never converts unsupported,
timed-out, blocked, or unexecuted checks into passes.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
WORKSPACE_PREFIX_RE = re.compile(
    r"(?:/home/runner/work/[^/\s]+/[^/\s]+|/Users/[^/\s]+/[^\s'\"]+|/tmp/[^\s'\"]+|/var/folders/[^\s'\"]+)"
)
TS_ERROR_RE = re.compile(r"\berror (TS\d+):\s*(.+)")
HOME_TS_DIAG_RE = re.compile(r":\d+:\s*([^(\n]+?)\s*\((TS\d+)\)\s*$")
MISSING_MOD_RE = re.compile(
    r"(?:Cannot find (?:module|package)|Module not found|Cannot resolve(?: module)?)\s+['\"]?([^'\"\s;]+)['\"]?",
    re.IGNORECASE,
)
BUN_API_RE = re.compile(r"\b(Bun\.[A-Za-z0-9_$.]+)")
JS_ERROR_RE = re.compile(r"\b(SyntaxError|ReferenceError|TypeError|RangeError|URIError|EvalError|Error):\s*(.+)")
NATIVE_ADDON_RE = re.compile(r"ERR_HOME_UNSUPPORTED_NATIVE_ADDON|\.node\b")
CRASH_RE = re.compile(r"\b(?:SIGSEGV|SIGILL|SIGABRT|Segmentation fault|Illegal instruction|panic:)\b", re.IGNORECASE)
SHELL_NOT_FOUND_RE = re.compile(r"(?:not found|No such file or directory|Permission denied)")

CATEGORY_LABELS = {
    "unbuilt-dist": "Missing build output (dist/)",
    "missing-test-runner": "Unsupported test runner or flag",
    "missing-host-api": "Missing Home/Node/Bun API",
    "native-addon": "Native addon (.node) unsupported",
    "missing-tool-bin": "Missing tool or package binary",
    "unsupported-flag": "Unsupported CLI flag or option",
    "rss-limit": "Memory limit exceeded (RSS)",
    "timeout": "Command time budget exhausted",
    "syntax-parse": "Syntax / parser / emitter error",
    "runtime-error": "JavaScript/TypeScript runtime error",
    "typecheck-error": "TypeScript typecheck error",
    "zero-invocations": "Exited 0 without invoking Home",
    "crash": "Runtime crash or signal",
    "setup-blocked": "Setup or dependency install failed",
    "unexecuted": "Not executed (budget or abort)",
    "build-failure": "Package build failed (see log)",
    "module-init-failure": "Module init failed (see log)",
    "test-failure": "Test suite failed (see log)",
    "other-failure": "Other runtime failure (see log)",
}


def normalize_text(text, max_len=240):
    cleaned = ANSI_RE.sub("", text or "").replace("\r", " ").strip()
    cleaned = " ".join(cleaned.split())
    cleaned = WORKSPACE_PREFIX_RE.sub("<work>", cleaned)
    if len(cleaned) > max_len:
        return cleaned[: max_len - 1].rstrip() + "…"
    return cleaned


def extract_diagnostic(log_text):
    """Extract the highest-signal error line from a raw command log."""
    if not log_text:
        return ""
    lines = []
    for raw in log_text.splitlines():
        line = ANSI_RE.sub("", raw).strip()
        if not line:
            continue
        if line.startswith("$ [") or line.startswith("ECOSYSTEM PEAK SAMPLED RSS:") or line.startswith("ECOSYSTEM RESULT:"):
            continue
        lines.append(line)
    if not lines:
        return ""

    priorities = (
        lambda s: s.startswith(("ECOSYSTEM LIMIT:", "ECOSYSTEM UNSUPPORTED:")),
        lambda s: bool(CRASH_RE.search(s)),
        lambda s: bool(NATIVE_ADDON_RE.search(s)),
        lambda s: bool(HOME_TS_DIAG_RE.search(s)),
        lambda s: bool(MISSING_MOD_RE.search(s)),
        lambda s: bool(JS_ERROR_RE.search(s)),
        lambda s: bool(TS_ERROR_RE.search(s)),
        lambda s: bool(SHELL_NOT_FOUND_RE.search(s)),
    )
    for predicate in priorities:
        for line in lines:
            if predicate(line):
                return normalize_text(line)
    return normalize_text(lines[-1])


def _is_dist_target(target):
    norm = target.lstrip("./")
    return norm.startswith("dist/") or "/dist/" in norm or norm.endswith((".cjs", ".mjs")) and "dist" in norm


def classify_check(check):
    """Classify a single non-passing check into a category and normalized signature."""
    status = check.get("status", "unknown")
    reason = check.get("reason") or ""
    diagnostic = check.get("diagnostic") or ""
    label = check.get("label") or ""
    combined = " | ".join(part for part in (reason, diagnostic) if part)

    if status == "not-run":
        return {"category": "unexecuted", "label": CATEGORY_LABELS["unexecuted"], "signature": "not-run"}

    if status == "timed-out" or "time budget exhausted" in combined:
        return {"category": "timeout", "label": CATEGORY_LABELS["timeout"], "signature": "timeout"}

    rss_match = re.search(r"RSS exceeded (\d+ MiB)", combined)
    if rss_match:
        return {
            "category": "rss-limit",
            "label": CATEGORY_LABELS["rss-limit"],
            "signature": f"rss-limit:{rss_match.group(1)}",
        }

    if CRASH_RE.search(combined):
        hit = CRASH_RE.search(combined).group(0)
        return {"category": "crash", "label": CATEGORY_LABELS["crash"], "signature": f"crash:{hit}"}

    if NATIVE_ADDON_RE.search(combined):
        return {
            "category": "native-addon",
            "label": CATEGORY_LABELS["native-addon"],
            "signature": "native-addon",
        }

    if "without executing JavaScript on" in combined:
        return {
            "category": "zero-invocations",
            "label": CATEGORY_LABELS["zero-invocations"],
            "signature": "zero-home-invocations",
        }

    if "test-scheduler" in combined or "test scheduler" in combined or "Unsupported test flag:" in combined:
        flag_hit = re.search(r"Unsupported test flag:\s*([^|;\n]+)", combined)
        sig = f"test-flag:{flag_hit.group(1).strip()}" if flag_hit else "test-scheduler"
        return {
            "category": "missing-test-runner",
            "label": CATEGORY_LABELS["missing-test-runner"],
            "signature": normalize_text(sig, 80),
        }

    no_script = re.search(r"No script or installed binary:\s*([^\s;|]+)", combined)
    if no_script:
        target = no_script.group(1)
        if _is_dist_target(target):
            norm = target.lstrip("./")
            return {
                "category": "unbuilt-dist",
                "label": CATEGORY_LABELS["unbuilt-dist"],
                "signature": f"unbuilt-dist:{norm}",
            }
        return {
            "category": "missing-tool-bin",
            "label": CATEGORY_LABELS["missing-tool-bin"],
            "signature": f"missing-bin:{target}",
        }

    pkg_bin = re.search(r"Package binary not installed:\s*([^\s;|]+)", combined)
    if pkg_bin:
        return {
            "category": "missing-tool-bin",
            "label": CATEGORY_LABELS["missing-tool-bin"],
            "signature": f"missing-bin:{pkg_bin.group(1)}",
        }

    if "requires a host API" in combined or "requires a package-manager host adapter" in combined:
        primary = reason or diagnostic
        sig = normalize_text(primary.split(";")[0].split("|")[0], 80)
        return {
            "category": "missing-host-api",
            "label": CATEGORY_LABELS["missing-host-api"],
            "signature": sig,
        }

    if "Unsupported runtime flag:" in combined or "Unsupported workspace filter flag:" in combined or "--conditions on" in combined:
        flag_match = re.search(r"Unsupported (?:runtime|workspace filter) flag:\s*([^;|]+)", combined)
        sig = f"flag:{flag_match.group(1).strip()}" if flag_match else "flag:--conditions"
        return {
            "category": "unsupported-flag",
            "label": CATEGORY_LABELS["unsupported-flag"],
            "signature": normalize_text(sig, 80),
        }

    missing_mod = MISSING_MOD_RE.search(combined)
    if missing_mod:
        specifier = missing_mod.group(1)
        cat = "missing-host-api" if specifier.startswith(("node:", "bun:", "bun")) else "runtime-error"
        return {
            "category": cat,
            "label": CATEGORY_LABELS[cat],
            "signature": f"missing-module:{specifier}",
        }

    home_ts = HOME_TS_DIAG_RE.search(combined)
    if home_ts:
        return {
            "category": "syntax-parse",
            "label": CATEGORY_LABELS["syntax-parse"],
            "signature": f"parser:{home_ts.group(2)} {normalize_text(home_ts.group(1), 56)}",
        }

    if "SyntaxError:" in combined:
        msg = combined.split("SyntaxError:", 1)[1].strip()
        return {
            "category": "syntax-parse",
            "label": CATEGORY_LABELS["syntax-parse"],
            "signature": "SyntaxError: " + normalize_text(msg, 70),
        }

    if "cannot emit module" in combined.lower():
        return {
            "category": "syntax-parse",
            "label": CATEGORY_LABELS["syntax-parse"],
            "signature": "emitter:cannot-emit-module",
        }

    ts_match = TS_ERROR_RE.search(combined)
    if ts_match:
        return {
            "category": "typecheck-error",
            "label": CATEGORY_LABELS["typecheck-error"],
            "signature": f"tsc:{ts_match.group(1)}",
        }

    bun_api = BUN_API_RE.search(combined)
    if bun_api and ("not implemented" in combined.lower() or "is not a function" in combined.lower() or "undefined" in combined.lower()):
        return {
            "category": "missing-host-api",
            "label": CATEGORY_LABELS["missing-host-api"],
            "signature": f"missing-api:{bun_api.group(1)}",
        }

    if "is not implemented" in combined.lower():
        primary = diagnostic or reason
        return {
            "category": "missing-host-api",
            "label": CATEGORY_LABELS["missing-host-api"],
            "signature": "not-implemented:" + normalize_text(primary.split("Error:", 1)[-1], 64),
        }

    js_err = JS_ERROR_RE.search(combined)
    if js_err:
        return {
            "category": "runtime-error",
            "label": CATEGORY_LABELS["runtime-error"],
            "signature": f"{js_err.group(1)}: {normalize_text(js_err.group(2), 70)}",
        }

    if check.get("lane") == "setup" or status == "blocked":
        return {
            "category": "setup-blocked",
            "label": CATEGORY_LABELS["setup-blocked"],
            "signature": normalize_text(combined, 80) or "setup-failed",
        }

    # Fallback by check kind when no detailed diagnostic was stored (e.g. legacy baseline).
    if "module initialization" in label:
        return {
            "category": "module-init-failure",
            "label": CATEGORY_LABELS["module-init-failure"],
            "signature": "module-init-failed",
        }
    suffix = label.rsplit(":", 1)[-1].strip() if ":" in label else label.strip()
    if suffix == "build":
        return {"category": "build-failure", "label": CATEGORY_LABELS["build-failure"], "signature": "build-failed"}
    if suffix == "test":
        return {"category": "test-failure", "label": CATEGORY_LABELS["test-failure"], "signature": "test-failed"}
    if suffix == "typecheck":
        return {
            "category": "typecheck-error",
            "label": CATEGORY_LABELS["typecheck-error"],
            "signature": "typecheck-failed",
        }
    return {
        "category": "other-failure",
        "label": CATEGORY_LABELS["other-failure"],
        "signature": normalize_text(combined, 80) or "other-failure",
    }


def _record_name(record):
    return record.get("name") or record.get("repository") or ""


def compute_parity(records):
    """Compare candidate (Home) checks against matched reference (Bun) checks."""
    matched_checks = 0
    both_passed = 0
    home_gap_failed = 0
    home_gap_unsupported = 0
    home_gap_other = 0
    both_failed = 0
    home_only_passed = 0
    per_repo = {}

    for record in records:
        name = _record_name(record)
        paired = {}
        for check in record.get("checks", []):
            lane = check.get("lane")
            label = check.get("label")
            if lane in ("candidate", "reference") and label:
                paired.setdefault(label, {})[lane] = check.get("status", "unknown")

        repo_both_passed = 0
        repo_gaps = 0
        repo_both_failed = 0
        repo_home_only = 0
        repo_matched = 0

        for pair in paired.values():
            if "candidate" not in pair or "reference" not in pair:
                continue
            repo_matched += 1
            matched_checks += 1
            cand = pair["candidate"]
            ref = pair["reference"]
            if ref == "passed" and cand == "passed":
                both_passed += 1
                repo_both_passed += 1
            elif ref == "passed" and cand != "passed":
                repo_gaps += 1
                if cand == "unsupported":
                    home_gap_unsupported += 1
                elif cand == "failed":
                    home_gap_failed += 1
                else:
                    home_gap_other += 1
            elif ref != "passed" and cand == "passed":
                home_only_passed += 1
                repo_home_only += 1
            else:
                both_failed += 1
                repo_both_failed += 1

        bun_passed = repo_both_passed + repo_gaps
        per_repo[name] = {
            "matched": repo_matched,
            "bun_passed": bun_passed,
            "both_passed": repo_both_passed,
            "home_gaps": repo_gaps,
            "both_failed": repo_both_failed,
            "home_only_passed": repo_home_only,
            "parity_rate": round(repo_both_passed / bun_passed * 100, 1) if bun_passed else None,
        }

    home_gaps = home_gap_failed + home_gap_unsupported + home_gap_other
    bun_passed_total = both_passed + home_gaps
    parity_rate = round(both_passed / bun_passed_total * 100, 1) if bun_passed_total else None

    top_gap_repos = [
        {"name": name, **stats}
        for name, stats in sorted(
            per_repo.items(),
            key=lambda item: (-item[1]["home_gaps"], -item[1]["bun_passed"], item[0].lower()),
        )
        if stats["home_gaps"] > 0
    ][:15]

    return {
        "matched_checks": matched_checks,
        "bun_passed": bun_passed_total,
        "both_passed": both_passed,
        "home_gaps": home_gaps,
        "home_gap_failed": home_gap_failed,
        "home_gap_unsupported": home_gap_unsupported,
        "home_gap_other": home_gap_other,
        "both_failed": both_failed,
        "home_only_passed": home_only_passed,
        "parity_rate": parity_rate,
        "top_gap_repos": top_gap_repos,
        "per_repo": per_repo,
    }


def compute_taxonomy(records, signature_limit=15):
    """Group non-passing candidate checks by category and concrete signature."""
    cat_checks = Counter()
    cat_repos = defaultdict(set)
    cat_bun_gaps = Counter()

    sig_checks = Counter()
    sig_repos = defaultdict(set)
    sig_bun_gaps = Counter()
    sig_meta = {}

    total_non_passing = 0
    for record in records:
        name = _record_name(record)
        ref_by_label = {
            c.get("label"): c.get("status")
            for c in record.get("checks", [])
            if c.get("lane") == "reference" and c.get("label")
        }
        for check in record.get("checks", []):
            if check.get("lane") != "candidate":
                continue
            if check.get("status") in ("passed", "not-applicable"):
                continue
            total_non_passing += 1
            info = classify_check(check)
            cat = info["category"]
            sig = info["signature"]
            is_bun_gap = ref_by_label.get(check.get("label")) == "passed"

            cat_checks[cat] += 1
            cat_repos[cat].add(name)
            if is_bun_gap:
                cat_bun_gaps[cat] += 1

            sig_checks[sig] += 1
            sig_repos[sig].add(name)
            if is_bun_gap:
                sig_bun_gaps[sig] += 1
            sig_meta.setdefault(sig, (cat, info["label"]))

    categories = [
        {
            "category": cat,
            "label": CATEGORY_LABELS.get(cat, cat),
            "checks": count,
            "repos": len(cat_repos[cat]),
            "bun_passing_checks": cat_bun_gaps[cat],
            "sample_repos": sorted(cat_repos[cat])[:5],
        }
        for cat, count in sorted(cat_checks.items(), key=lambda item: (-item[1], item[0]))
    ]

    top_signatures = [
        {
            "signature": sig,
            "category": sig_meta[sig][0],
            "label": sig_meta[sig][1],
            "checks": count,
            "repos": len(sig_repos[sig]),
            "bun_passing_checks": sig_bun_gaps[sig],
            "sample_repos": sorted(sig_repos[sig])[:5],
        }
        for sig, count in sorted(
            sig_checks.items(),
            key=lambda item: (-item[1], -len(sig_repos[item[0]]), item[0]),
        )[:signature_limit]
    ]

    return {
        "total_non_passing_checks": total_non_passing,
        "categories": categories,
        "top_signatures": top_signatures,
    }


def analyze_records(records, signature_limit=15):
    """Build combined parity and failure taxonomy analytics for a record list."""
    parity = compute_parity(records)
    taxonomy = compute_taxonomy(records, signature_limit=signature_limit)
    return {
        "parity": {k: v for k, v in parity.items() if k != "per_repo"},
        "per_repo_parity": parity["per_repo"],
        "taxonomy": taxonomy,
    }


def diff_runs(before_records, after_records):
    """Diff candidate check outcomes between two runs, flagging consumer SHA changes."""
    before_map = {_record_name(r): r for r in before_records}
    after_map = {_record_name(r): r for r in after_records}

    added_repos = sorted(set(after_map) - set(before_map))
    removed_repos = sorted(set(before_map) - set(after_map))
    shared_repos = sorted(set(before_map) & set(after_map))

    improved = []
    regressed = []
    newly_executed = []
    lost_execution = []
    source_changed_repos = []

    executed_states = {"passed", "failed", "timed-out"}
    unexecuted_states = {"unsupported", "not-run"}

    for name in shared_repos:
        before = before_map[name]
        after = after_map[name]
        same_sha = bool(before.get("sha") and before.get("sha") == after.get("sha"))
        if not same_sha:
            source_changed_repos.append({
                "name": name,
                "before_sha": before.get("sha"),
                "after_sha": after.get("sha"),
            })
        b_checks = {
            c.get("label"): c.get("status")
            for c in before.get("checks", [])
            if c.get("lane") == "candidate" and c.get("label")
        }
        a_checks = {
            c.get("label"): c.get("status")
            for c in after.get("checks", [])
            if c.get("lane") == "candidate" and c.get("label")
        }
        for label in sorted(set(b_checks) & set(a_checks)):
            bs, as_ = b_checks[label], a_checks[label]
            if bs == as_:
                continue
            entry = {
                "repository": name,
                "label": label,
                "before": bs,
                "after": as_,
                "controlled": same_sha,
            }
            if bs != "passed" and as_ == "passed":
                improved.append(entry)
            elif bs == "passed" and as_ != "passed":
                regressed.append(entry)
            if bs in unexecuted_states and as_ in executed_states:
                newly_executed.append(entry)
            elif bs in executed_states and as_ in unexecuted_states:
                lost_execution.append(entry)

    before_parity = compute_parity(before_records)
    after_parity = compute_parity(after_records)

    return {
        "shared_repositories": len(shared_repos),
        "added_repositories": added_repos,
        "removed_repositories": removed_repos,
        "source_changed_repositories": len(source_changed_repos),
        "controlled_improvements": sum(1 for item in improved if item["controlled"]),
        "controlled_regressions": sum(1 for item in regressed if item["controlled"]),
        "improved": improved,
        "regressed": regressed,
        "newly_executed": newly_executed,
        "lost_execution": lost_execution,
        "parity_before": before_parity["parity_rate"],
        "parity_after": after_parity["parity_rate"],
    }


def _load_records(path):
    data = json.loads(Path(path).read_text())
    if isinstance(data, dict):
        if "records" in data:
            return data["records"]
        if "results" in data:
            return data["results"]
    if isinstance(data, list):
        return data
    raise ValueError(f"Unrecognized ecosystem JSON structure in {path}")


def merge_record_sets(record_lists, require_same_home_sha=True):
    """Merge multiple record lists into a single per-repository map."""
    merged = {}
    home_shas = set()
    for records in record_lists:
        for record in records:
            name = _record_name(record)
            if not name:
                continue
            sha = record.get("home_sha") or record.get("engine_sha")
            if sha:
                home_shas.add(sha)
            merged[name] = record
    if require_same_home_sha and len(home_shas) > 1:
        raise ValueError(
            "Cannot merge runs from different Home revisions: " + ", ".join(sorted(home_shas))
        )
    return [merged[name] for name in sorted(merged, key=str.lower)]


def format_analysis_markdown(analysis):
    parity = analysis["parity"]
    taxonomy = analysis["taxonomy"]
    lines = ["## Ecosystem Failure & Parity Analysis", ""]
    rate = f"{parity['parity_rate']:.1f}%" if parity["parity_rate"] is not None else "—"
    lines += [
        "### Bun-vs-Home Reference Parity",
        "",
        "| Metric | Value |",
        "| --- | ---: |",
        f"| Matched checks (Home vs Bun) | {parity['matched_checks']:,} |",
        f"| Reference Bun passing checks | {parity['bun_passed']:,} |",
        f"| Passing on both Home & Bun | {parity['both_passed']:,} |",
        f"| True Home gaps (Bun passes, Home fails/unsupported) | **{parity['home_gaps']:,}** ({parity['home_gap_failed']:,} failing, {parity['home_gap_unsupported']:,} unsupported) |",
        f"| Both failing (upstream / environment) | {parity['both_failed']:,} |",
        f"| Bun-passing parity rate | **{rate}** |",
        "",
        "### Failure & Unsupported Taxonomy",
        "",
        "| Category | Checks | Repos | Bun-Passing Gaps |",
        "| --- | ---: | ---: | ---: |",
    ]
    for item in taxonomy["categories"]:
        lines.append(
            f"| {item['label']} | {item['checks']:,} | {item['repos']} | {item['bun_passing_checks']:,} |"
        )
    if taxonomy["top_signatures"]:
        lines += [
            "",
            "### Top Blocker Signatures",
            "",
            "| Signature | Category | Checks | Repos | Bun-Passing Gaps |",
            "| --- | --- | ---: | ---: | ---: |",
        ]
        for sig in taxonomy["top_signatures"][:10]:
            safe_sig = sig["signature"].replace("|", "\\|").replace("`", "'")
            lines.append(
                f"| `{safe_sig}` | {sig['label']} | {sig['checks']:,} | {sig['repos']} | {sig['bun_passing_checks']:,} |"
            )
    return "\n".join(lines) + "\n"


def format_diff_markdown(diff):
    lines = [
        "## Ecosystem Run Diff",
        "",
        f"- Shared repositories: **{diff['shared_repositories']}** "
        f"(+{len(diff['added_repositories'])} added, -{len(diff['removed_repositories'])} removed, "
        f"{diff['source_changed_repositories']} with changed consumer SHA)",
        f"- Improved checks: **{len(diff['improved'])}** ({diff['controlled_improvements']} controlled at same SHA)",
        f"- Regressed checks: **{len(diff['regressed'])}** ({diff['controlled_regressions']} controlled at same SHA)",
        f"- Newly executed checks: **{len(diff['newly_executed'])}** · Lost execution: **{len(diff['lost_execution'])}**",
        f"- Bun-passing parity rate: **{diff['parity_before']}%** -> **{diff['parity_after']}%**",
    ]
    return "\n".join(lines) + "\n"


ACTIONABLE_CATEGORIES = {
    "missing-host-api",
    "syntax-parse",
    "missing-test-runner",
    "unsupported-flag",
    "runtime-error",
    "rss-limit",
    "timeout",
    "crash",
    "native-addon",
}


def build_action_plan(analysis, limit=12):
    """Rank concrete Home fix targets by Bun-passing gaps, affected repos, and check volume."""
    sigs = analysis.get("taxonomy", {}).get("top_signatures", [])
    ranked = [s for s in sigs if s.get("category") in ACTIONABLE_CATEGORIES]
    ranked.sort(key=lambda s: (-s.get("bun_passing_checks", 0), -s.get("repos", 0), -s.get("checks", 0), s.get("signature", "")))
    return [
        {
            "priority": idx + 1,
            "signature": item["signature"],
            "category": item["category"],
            "category_label": item["label"],
            "bun_passing_gaps": item.get("bun_passing_checks", 0),
            "total_checks": item.get("checks", 0),
            "affected_repos": item.get("repos", 0),
            "sample_repos": item.get("sample_repos", []),
        }
        for idx, item in enumerate(ranked[:limit])
    ]


def format_action_plan_markdown(plan):
    lines = [
        "## Ranked Home Engineering Action Plan",
        "",
        "Prioritized by **Bun-passing gaps** (tests/scripts that pass on Bun and fail on Home), then affected repo count and total candidate checks.",
        "",
        "| # | Blocker Signature | Category | Bun Gaps | Repos | Checks | Sample Repos |",
        "| ---: | --- | --- | ---: | ---: | ---: | --- |",
    ]
    for item in plan:
        sig = item["signature"].replace("|", "\\|").replace("`", "'")
        samples = ", ".join(item["sample_repos"][:3])
        lines.append(
            f"| {item['priority']} | `{sig}` | {item['category_label']} | **{item['bun_passing_gaps']}** | "
            f"{item['affected_repos']} | {item['total_checks']:,} | {samples} |"
        )
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, help="Snapshot, bootstrap, report.json, or evidence JSON to analyze")
    parser.add_argument("--merge", nargs="+", type=Path, metavar="FILE",
                        help="Merge multiple report.json/snapshot.json files from the same Home revision")
    parser.add_argument("--diff", nargs=2, type=Path, metavar=("BEFORE", "AFTER"), help="Diff two snapshots or reports")
    parser.add_argument("--diff-baseline", type=Path, help="Optional baseline snapshot to diff merged/snapshot records against")
    parser.add_argument("--action-plan", action="store_true", help="Emit a ranked Home engineering fix plan")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON instead of Markdown")
    args = parser.parse_args()
    if args.diff:
        result = diff_runs(_load_records(args.diff[0]), _load_records(args.diff[1]))
        print(json.dumps(result, indent=2) if args.as_json else format_diff_markdown(result))
    elif args.merge or args.snapshot:
        if args.snapshot and not args.merge:
            raw = json.loads(args.snapshot.read_text())
            if isinstance(raw, dict) and "taxonomy" in raw and "records" not in raw and "results" not in raw:
                analysis = {"parity": raw.get("parity", {}), "taxonomy": raw["taxonomy"]}
                diff = raw.get("diff_vs_baseline")
            else:
                records = _load_records(args.snapshot)
                analysis = analyze_records(records)
                diff = None
                if args.diff_baseline:
                    names = {_record_name(r) for r in records}
                    baseline = [r for r in _load_records(args.diff_baseline) if _record_name(r) in names]
                    diff = diff_runs(baseline, records)
        else:
            records = merge_record_sets([_load_records(p) for p in args.merge])
            analysis = analyze_records(records)
            diff = None
            if args.diff_baseline:
                names = {_record_name(r) for r in records}
                baseline = [r for r in _load_records(args.diff_baseline) if _record_name(r) in names]
                diff = diff_runs(baseline, records)
        if args.action_plan:
            plan = build_action_plan(analysis)
            print(json.dumps(plan, indent=2) if args.as_json else format_action_plan_markdown(plan))
            return
        if args.as_json:
            payload = {"analysis": analysis}
            if diff is not None:
                payload["diff_vs_baseline"] = diff
            print(json.dumps(payload, indent=2))
        else:
            out = format_analysis_markdown(analysis)
            if diff is not None:
                out += "\n" + format_diff_markdown(diff)
            print(out)
    else:
        parser.error("Provide --snapshot, --merge, or --diff")


if __name__ == "__main__":
    main()
