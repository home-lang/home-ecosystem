---
name: ecosystem-triage
description: Run and maintain zig-js-ecosystem (home-lang/home-ecosystem) compatibility waves, Darwin/CI triage evidence, inventory reports, and reusable workflow validation for Home + pinned zig-js. Use when editing scripts/*.py, TRIAGE.md, inventory.json, evidence/*.json, or .github/workflows/*.yml.
---

# Ecosystem compatibility & wave triage (`zig-js-ecosystem`)

Read [`AGENTS.md`](../../../AGENTS.md) and [`TRIAGE.md`](../../../TRIAGE.md)
before changing runners, inventories, or evidence reports.

## 1. Repository map

- Orchestration & analysis: [`scripts/`](../../../scripts/) (`run.py`, `local_run.py`, `discover.py`, `analyze.py`, `report.py`, `provenance.py`, `runtime.py`, `site_data.py`, `update_readme.py`, `dependencies.mjs`)
- Configuration & evidence: [`config.json`](../../../config.json), [`inventory.json`](../../../inventory.json), [`evidence/`](../../../evidence/), [`TRIAGE.md`](../../../TRIAGE.md), [`site/`](../../../site/)
- Workflows: [`.github/workflows/`](../../../.github/workflows/) (`ecosystem.yml`, `validate.yml`, `deploy-site.yml`)

## 2. Hard evidence & honesty rules

1. **Exact unified `home` binary linked against pinned `zig-js`:** Every
   candidate JS/TS execution must run on the exact tested `home-lang/home`
   unified `home` binary linked against its pinned `zig-js` archive. Keep
   reference Bun runs and native Zig checks as separate evidence.
2. **Never fabricate passes:** Missing host APIs, unexecuted tests, absent
   artifacts, empty inventories, failed installs, or timeouts must NEVER be
   classified as passing. Never stub fake Bun/Node APIs to inflate scores.
3. **Preserve exclusions & provenance:** Inventories and reports must retain
   exclusions, unsupported checks, and immutable commit revisions. Public
   compatibility claims require actual runtime evidence, never orchestration
   unit tests alone.
4. **Clean checkouts & safe scripts:** Evaluate package commands in a clean
   candidate checkout, keep reference artifacts separate, and NEVER invoke
   publish/deploy/release scripts as compatibility checks.
5. **Immutable workflow pins:** Keep the reusable workflow caller in
   `home-lang/home` pinned to an immutable suite commit; never introduce PATs
   or consumer credentials to bypass the reusable-workflow design.

## 3. Verification commands

```bash
python3 -m unittest discover -s tests -v
actionlint                                # required before pushing workflow YAML changes
```

## 4. Commit conventions

- Push small conventional commits directly to `origin/main` as the human author,
  with no `Co-Authored-By` trailers.
