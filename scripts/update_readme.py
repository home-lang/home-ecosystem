#!/usr/bin/env python3
"""Render the ecosystem compatibility summary and per-repo table into README.md."""
import argparse
from collections import defaultdict
import json
from pathlib import Path

import analyze

ROOT = Path(__file__).resolve().parents[1]
START_MARKER = "<!-- ECOSYSTEM_STATUS:START -->"
END_MARKER = "<!-- ECOSYSTEM_STATUS:END -->"
DASHBOARD_URL = "https://home-lang.github.io/home-ecosystem"
DEFAULT_PRIORITIES = ("stacksjs/stacks", "stacksjs/stx", "pantry-pm/pantry", "stacksjs/harness")


def _safe(value):
    return str(value or "").replace("|", "\\|").replace("\n", " ").strip()


def _lane_totals(record, lane):
    counts = (record or {}).get("lanes", {}).get(lane, {})
    total = sum(counts.values())
    passed = counts.get("passed", 0)
    return passed, total


def _native_totals(record):
    lanes = (record or {}).get("lanes", {})
    counts = {}
    for lane_name in ("native-zig", "native"):
        for status, count in lanes.get(lane_name, {}).items():
            if status != "not-applicable":
                counts[status] = counts.get(status, 0) + count
    total = sum(counts.values())
    passed = counts.get("passed", 0)
    return passed, total


def classify_row(selected, record):
    name = selected["full_name"]
    owner = name.split("/", 1)[0]
    language = selected.get("language") or "Other"
    status = (record or {}).get("status", "unknown")
    cand_passed, cand_total = _lane_totals(record, "candidate")
    ref_passed, ref_total = _lane_totals(record, "reference")
    native_passed, native_total = _native_totals(record)

    if status == "passed":
        badge = "✅ Passing"
        works = "100%"
        checks_cell = f"{cand_passed}/{cand_total}"
        bucket = "passed"
    elif cand_total > 0 and cand_passed > 0:
        pct = round(cand_passed / cand_total * 100)
        badge = "🟡 Partial"
        works = f"{pct}%"
        checks_cell = f"{cand_passed}/{cand_total}"
        bucket = "partial"
    elif status == "unsupported":
        badge = "⚠️ Unsupported"
        works = "0%" if cand_total else "—"
        checks_cell = f"0/{cand_total}" if cand_total else "Unsupported"
        bucket = "unsupported"
    elif status == "not-run":
        badge = "⏸️ Not run"
        works = "0%" if cand_total else "—"
        checks_cell = f"0/{cand_total}" if cand_total else "Not run"
        bucket = "failed"
    elif status == "blocked":
        badge = "🚫 Blocked"
        works = "0%"
        checks_cell = f"0/{cand_total}" if cand_total else "Setup failed"
        bucket = "blocked"
    elif status == "failed":
        badge = "❌ Failing"
        works = "0%"
        checks_cell = f"0/{cand_total}" if cand_total else "Failed"
        bucket = "failed"
    elif status == "native-only":
        if native_total > 0:
            pct = round(native_passed / native_total * 100)
            icon = "✅" if native_passed == native_total else ("🟡" if native_passed > 0 else "❌")
            badge = f"{icon} Native Zig"
            works = f"{pct}% (Zig)"
            checks_cell = f"{native_passed}/{native_total} Zig"
        else:
            badge = "⚙️ Native Zig"
            works = "—"
            checks_cell = "Native Zig"
        bucket = "native-only"
    elif status == "not-applicable":
        badge = "➖ N/A"
        works = "—"
        checks_cell = "No JS/TS/Zig consumer"
        bucket = "not-applicable"
    else:
        badge = "⏳ Pending"
        works = "—"
        checks_cell = "Awaiting run"
        bucket = "pending"

    ref_cell = f"{ref_passed}/{ref_total}" if ref_total else "—"
    source = (record or {}).get("source") or {}
    provenance = (record or {}).get("provenance") or {}
    is_legacy = source.get("repository") in ("zig-utils/zig-js", "zig-utils/zig-js-ecosystem")
    home_sha = None
    if record:
        home_sha = provenance.get("home_ref") if is_legacy else (record.get("home_sha") or record.get("engine_sha"))
    measured_at = source.get("measured_at", "")
    release_tag = source.get("release_tag") or provenance.get("release_tag") or ""

    return {
        "name": name,
        "owner": owner,
        "language": language,
        "status": status,
        "bucket": bucket,
        "badge": badge,
        "works": works,
        "checks_cell": checks_cell,
        "ref_cell": ref_cell,
        "cand_passed": cand_passed,
        "cand_total": cand_total,
        "ref_passed": ref_passed,
        "ref_total": ref_total,
        "native_passed": native_passed,
        "native_total": native_total,
        "measured": bool(record and source),
        "is_legacy": is_legacy,
        "home_sha": home_sha,
        "measured_at": measured_at,
        "release_tag": release_tag,
        "dashboard_url": f"{DASHBOARD_URL}/repos/{name.replace('/', '--')}/",
    }


def render_section(snapshot, priorities=DEFAULT_PRIORITIES):
    inventory = snapshot["inventory"]
    records = {r["name"]: r for r in snapshot.get("records", [])}
    rows = [classify_row(item, records.get(item["full_name"])) for item in inventory["selected"]]
    rows.sort(key=lambda r: r["name"].lower())
    analysis = snapshot.get("analysis") or analyze.analyze_records(snapshot.get("records", []))
    parity = analysis.get("parity") or {}
    taxonomy = analysis.get("taxonomy") or {}

    total_repos = len(rows)
    measured_repos = sum(1 for r in rows if r["measured"])
    total_cand_passed = sum(r["cand_passed"] for r in rows)
    total_cand = sum(r["cand_total"] for r in rows)
    overall_pct = f"{(total_cand_passed / total_cand * 100):.1f}%" if total_cand else "—"

    buckets = defaultdict(int)
    for r in rows:
        buckets[r["bucket"]] += 1

    home_rows = [r for r in rows if r["measured"] and not r["is_legacy"]]
    legacy_rows = [r for r in rows if r["measured"] and r["is_legacy"]]
    latest_measured = max((r["measured_at"] for r in rows if r["measured_at"]), default="")
    latest_date = latest_measured[:10] if latest_measured else inventory.get("generated_at", "unknown")

    lines = ["## Ecosystem Compatibility Status", ""]

    if home_rows:
        newest = max(home_rows, key=lambda r: (r["measured_at"], bool(r["release_tag"]), bool(r["home_sha"])))
        sha = newest["home_sha"] or ""
        sha_link = f"[`{sha[:10]}`](https://github.com/home-lang/home/commit/{sha})" if sha else "unknown"
        release_note = f" (release `{newest['release_tag']}`)" if newest.get("release_tag") else ""
        lines.append(
            f"> **Latest Home measurement:** {sha_link}{release_note} · measured `{latest_date}` · "
            f"[Interactive STX Dashboard]({DASHBOARD_URL}/)"
        )
        if legacy_rows:
            lines.append(
                f"> ({len(home_rows)} repositories measured on Home directly; "
                f"{len(legacy_rows)} retained from prior baseline pending completion.)"
            )
    elif legacy_rows:
        newest = max(legacy_rows, key=lambda r: r["measured_at"])
        sha = newest["home_sha"] or ""
        sha_link = f"[`{sha[:10]}`](https://github.com/home-lang/home/commit/{sha})" if sha else "pre-transfer build"
        lines.append("> [!NOTE]")
        lines.append(
            f"> **Baseline snapshot (`{latest_date}`, Home {sha_link}):** "
            f"Seeded from the latest pre-transfer `zig-js` + Home run while the first `home-ecosystem` CI run completes. "
            f"This table updates automatically on every completed `home-ecosystem` run and Home version release."
        )
    else:
        lines.append("> [!NOTE]")
        lines.append(
            "> **Awaiting first Home measurement:** No completed ecosystem run has reported yet. "
            "This table updates automatically once the first `home-ecosystem` CI run finishes."
        )

    lines += [
        "",
        "### Summary",
        "",
        "| Metric | Value |",
        "| --- | ---: |",
        f"| Tracked repositories | **{total_repos}** |",
        f"| Measured repositories | **{measured_repos} / {total_repos}** |",
        f"| Candidate JS/TS check pass rate (Home) | **{overall_pct}** ({total_cand_passed:,} / {total_cand:,} checks) |",
    ]
    if parity.get("bun_passed"):
        lines.append(
            f"| Bun-passing parity (Home vs Reference Bun) | **{parity['parity_rate']:.1f}%** "
            f"({parity['both_passed']:,} / {parity['bun_passed']:,} Bun-passing checks; "
            f"{parity['home_gaps']:,} Home gaps, {parity['both_failed']:,} upstream-broken) |"
        )
    lines += [
        f"| ✅ Fully passing | {buckets['passed']} |",
        f"| 🟡 Partially working | {buckets['partial']} |",
        f"| ❌ Failing | {buckets['failed']} |",
        f"| ⚠️ Unsupported | {buckets['unsupported']} |",
        f"| 🚫 Setup blocked | {buckets['blocked']} |",
        f"| ⚙️ Native Zig only | {buckets['native-only']} |",
        f"| ➖ Not applicable | {buckets['not-applicable']} |",
        f"| ⏳ Pending | {buckets['pending']} |",
        "",
    ]

    by_name = {r["name"]: r for r in rows}
    priority_rows = [by_name[name] for name in priorities if name in by_name]
    if priority_rows:
        lines += [
            "### Priority Integrations",
            "",
            "| Repository | Language | Status | Works | Home checks | Reference (Bun) | Details |",
            "| --- | --- | --- | ---: | ---: | ---: | --- |",
        ]
        for r in priority_rows:
            lines.append(
                f"| [{_safe(r['name'])}](https://github.com/{r['name']}) | {_safe(r['language'])} | "
                f"{r['badge']} | **{r['works']}** | {r['checks_cell']} | {r['ref_cell']} | "
                f"[Report]({r['dashboard_url']}) |"
            )
        lines.append("")

    by_owner = defaultdict(list)
    for r in rows:
        by_owner[r["owner"]].append(r)

    lines += [
        "### By Organization",
        "",
        "| Organization | Repos | ✅ Pass | 🟡 Partial | ❌/⚠️/🚫 Gaps | ⚙️ Zig / ➖ N/A | Candidate Pass % |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for owner in sorted(by_owner, key=lambda o: (-len(by_owner[o]), o.lower())):
        group = by_owner[owner]
        o_passed = sum(1 for r in group if r["bucket"] == "passed")
        o_partial = sum(1 for r in group if r["bucket"] == "partial")
        o_gaps = sum(1 for r in group if r["bucket"] in ("failed", "unsupported", "blocked"))
        o_other = sum(1 for r in group if r["bucket"] in ("native-only", "not-applicable", "pending"))
        c_pass = sum(r["cand_passed"] for r in group)
        c_tot = sum(r["cand_total"] for r in group)
        pct = f"{round(c_pass / c_tot * 100)}% ({c_pass}/{c_tot})" if c_tot else "—"
        lines.append(
            f"| [{_safe(owner)}](https://github.com/{owner}) | {len(group)} | "
            f"{o_passed} | {o_partial} | {o_gaps} | {o_other} | {pct} |"
        )

    categories = taxonomy.get("categories") or []
    if categories:
        lines += [
            "",
            "### Top Ecosystem Blockers",
            "",
            "| Category | Candidate Checks | Affected Repos | Bun-Passing Gaps |",
            "| --- | ---: | ---: | ---: |",
        ]
        for cat in categories[:8]:
            lines.append(
                f"| {_safe(cat['label'])} | {cat['checks']:,} | {cat['repos']} | {cat['bun_passing_checks']:,} |"
            )

    lines += [
        "",
        f"### All Tracked Repositories ({total_repos})",
        "",
        "Status legend: ✅ **Passing** (100% of candidate checks pass on Home) · "
        "🟡 **Partial** (some candidate checks pass) · "
        "❌ **Failing** (0% pass) · "
        "⚠️ **Unsupported** (missing host API/test scheduler) · "
        "🚫 **Blocked** (dependency/setup failed) · "
        "⚙️ **Native Zig** (built with `zig build`, separate from JS/TS runtime) · "
        "➖ **N/A** (no JS/TS/Zig consumer) · "
        "⏳ **Pending** (awaiting first measurement).",
        "",
        "| Repository | Language | Status | Works | Home checks | Reference (Bun) | Details |",
        "| --- | --- | --- | ---: | ---: | ---: | --- |",
    ]
    for r in rows:
        lines.append(
            f"| [{_safe(r['name'])}](https://github.com/{r['name']}) | {_safe(r['language'])} | "
            f"{r['badge']} | {r['works']} | {r['checks_cell']} | {r['ref_cell']} | "
            f"[Report]({r['dashboard_url']}) |"
        )
    lines.append("")
    return "\n".join(lines)


def update_readme_text(readme_text, rendered_section):
    if START_MARKER not in readme_text or END_MARKER not in readme_text:
        raise ValueError(f"README must contain {START_MARKER} and {END_MARKER} markers")
    before, rest = readme_text.split(START_MARKER, 1)
    _, after = rest.split(END_MARKER, 1)
    return f"{before}{START_MARKER}\n{rendered_section.rstrip()}\n{END_MARKER}{after}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, default=ROOT / "site/data/snapshot.json")
    parser.add_argument("--readme", type=Path, default=ROOT / "README.md")
    parser.add_argument("--config", type=Path, default=ROOT / "config.json")
    args = parser.parse_args()

    snapshot = json.loads(args.snapshot.read_text())
    config = json.loads(args.config.read_text()) if args.config.is_file() else {}
    priorities = tuple(config.get("priority_repositories", DEFAULT_PRIORITIES))
    section = render_section(snapshot, priorities=priorities)
    updated = update_readme_text(args.readme.read_text(), section)
    args.readme.write_text(updated)
    print(f"Updated {args.readme} with {len(snapshot['inventory']['selected'])} tracked repositories")


if __name__ == "__main__":
    main()
