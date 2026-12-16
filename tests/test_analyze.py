import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import analyze

SHA_A = "a" * 40
SHA_B = "b" * 40


class AnalyzerTests(unittest.TestCase):
    def test_extract_diagnostic_prioritizes_signal_and_normalizes_paths(self):
        log = (
            '$ ["/bin/sh", "-c", "bun run build"]\n'
            "info: starting build\n"
            "\x1b[31mError: Cannot find module 'node:http2' from /home/runner/work/home-ecosystem/home-ecosystem/.work/a/b.ts\x1b[0m\n"
            "  at /Users/dev/project/index.ts:12:4\n"
            "ECOSYSTEM PEAK SAMPLED RSS: 12000 KiB; limit 3072 MiB\n"
            "ECOSYSTEM RESULT: failed, exit 1\n"
        )
        diag = analyze.extract_diagnostic(log)
        self.assertIn("Cannot find module 'node:http2'", diag)
        self.assertNotIn("/home/runner/work/", diag)
        self.assertNotIn("\x1b", diag)
        self.assertIn("<work>", diag)

        rss_log = (
            "$ [\"cmd\"]\n"
            "working...\n"
            "ECOSYSTEM PEAK SAMPLED RSS: 3200000 KiB; limit 3072 MiB\n"
            "ECOSYSTEM LIMIT: sampled command tree RSS exceeded 3072 MiB\n"
            "ECOSYSTEM RESULT: failed, exit -9\n"
        )
        self.assertEqual(
            analyze.extract_diagnostic(rss_log),
            "ECOSYSTEM LIMIT: sampled command tree RSS exceeded 3072 MiB",
        )

    def test_classify_check_distinguishes_root_causes(self):
        cases = [
            ({"status": "failed", "reason": "sampled command tree RSS exceeded 3072 MiB"}, "rss-limit", "rss-limit:3072 MiB"),
            ({"status": "timed-out", "reason": "command time budget exhausted"}, "timeout", "timeout"),
            ({"status": "not-run", "reason": "repository time budget exhausted"}, "unexecuted", "not-run"),
            ({"status": "unsupported", "reason": "No script or installed binary: ./dist/index.js"}, "unbuilt-dist", "unbuilt-dist:dist/index.js"),
            ({"status": "unsupported", "reason": "Package binary not installed: vite"}, "missing-tool-bin", "missing-bin:vite"),
            ({"status": "unsupported", "reason": "Unsupported test flag: --watch", "diagnostic": "ECOSYSTEM UNSUPPORTED: Unsupported test flag: --watch"}, "missing-test-runner", "test-flag:--watch"),
            ({"status": "failed", "diagnostic": "Error: Cannot find module 'node:worker_threads'"}, "missing-host-api", "missing-module:node:worker_threads"),
            ({"status": "failed", "diagnostic": "Error: cannot resolve module node:https from <work>"}, "missing-host-api", "missing-module:node:https"),
            ({"status": "failed", "diagnostic": "ERR_HOME_UNSUPPORTED_NATIVE_ADDON: lightningcss.node"}, "native-addon", "native-addon"),
            ({"status": "failed", "diagnostic": "SyntaxError: Unexpected token 'export'"}, "syntax-parse", "SyntaxError: Unexpected token 'export'"),
            ({"status": "failed", "diagnostic": "<work>:143638: Expression expected. (TS1109)"}, "syntax-parse", "parser:TS1109 Expression expected."),
            ({"status": "failed", "diagnostic": "Error: cannot emit module <work>"}, "syntax-parse", "emitter:cannot-emit-module"),
            ({"status": "failed", "diagnostic": "Error: Home Transpiler option target is not implemented"}, "missing-host-api", "not-implemented:Home Transpiler option target is not implemented"),
            ({"status": "failed", "diagnostic": "src/a.ts(4,1): error TS2322: Type 'string' is not assignable"}, "typecheck-error", "tsc:TS2322"),
            ({"status": "unsupported", "reason": "Command exited zero without executing JavaScript on Home"}, "zero-invocations", "zero-home-invocations"),
            ({"status": "failed", "diagnostic": "Illegal instruction at 0x1234"}, "crash", "crash:Illegal instruction"),
            ({"status": "failed", "label": ".: build"}, "build-failure", "build-failed"),
            ({"status": "failed", "label": ".: module initialization src/index.ts"}, "module-init-failure", "module-init-failed"),
        ]
        for check, expected_cat, expected_sig in cases:
            with self.subTest(expected_cat=expected_cat):
                got = analyze.classify_check(check)
                self.assertEqual(got["category"], expected_cat)
                self.assertEqual(got["signature"], expected_sig)

    def test_parity_and_taxonomy_separate_home_gaps_from_upstream_failures(self):
        records = [
            {
                "name": "stacksjs/alpha",
                "sha": SHA_A,
                "checks": [
                    {"label": ".: build", "lane": "candidate", "status": "passed", "home_invocations": 1},
                    {"label": ".: build", "lane": "reference", "status": "passed"},
                    {"label": ".: test", "lane": "candidate", "status": "failed", "diagnostic": "Cannot find module 'node:http2'"},
                    {"label": ".: test", "lane": "reference", "status": "passed"},
                    {"label": ".: smoke", "lane": "candidate", "status": "unsupported", "reason": "bun build requires a host API"},
                    {"label": ".: smoke", "lane": "reference", "status": "passed"},
                    {"label": ".: typecheck", "lane": "candidate", "status": "failed", "diagnostic": "src/x.ts: error TS2304: missing"},
                    {"label": ".: typecheck", "lane": "reference", "status": "failed"},
                ],
            },
            {
                "name": "stacksjs/beta",
                "sha": SHA_A,
                "checks": [
                    {"label": ".: test", "lane": "candidate", "status": "failed", "diagnostic": "Cannot find module 'node:http2'"},
                    {"label": ".: test", "lane": "reference", "status": "passed"},
                ],
            },
        ]
        analysis = analyze.analyze_records(records)
        parity = analysis["parity"]
        self.assertEqual(parity["matched_checks"], 5)
        self.assertEqual(parity["bun_passed"], 4)
        self.assertEqual(parity["both_passed"], 1)
        self.assertEqual(parity["home_gaps"], 3)
        self.assertEqual(parity["home_gap_failed"], 2)
        self.assertEqual(parity["home_gap_unsupported"], 1)
        self.assertEqual(parity["both_failed"], 1)
        self.assertEqual(parity["parity_rate"], 25.0)
        self.assertEqual(parity["top_gap_repos"][0]["name"], "stacksjs/alpha")
        self.assertEqual(parity["top_gap_repos"][0]["home_gaps"], 2)

        top_sig = analysis["taxonomy"]["top_signatures"][0]
        self.assertEqual(top_sig["signature"], "missing-module:node:http2")
        self.assertEqual(top_sig["checks"], 2)
        self.assertEqual(top_sig["repos"], 2)
        self.assertEqual(top_sig["bun_passing_checks"], 2)

    def test_diff_runs_tracks_controlled_vs_source_changed_transitions(self):
        before = [
            {
                "name": "stacksjs/a",
                "sha": SHA_A,
                "checks": [
                    {"label": ".: build", "lane": "candidate", "status": "failed"},
                    {"label": ".: test", "lane": "candidate", "status": "unsupported"},
                    {"label": ".: smoke", "lane": "candidate", "status": "passed"},
                ],
            },
            {
                "name": "stacksjs/b",
                "sha": SHA_A,
                "checks": [
                    {"label": ".: build", "lane": "candidate", "status": "failed"},
                ],
            },
        ]
        after = [
            {
                "name": "stacksjs/a",
                "sha": SHA_A,  # Controlled comparison (same consumer SHA)
                "checks": [
                    {"label": ".: build", "lane": "candidate", "status": "passed"},
                    {"label": ".: test", "lane": "candidate", "status": "failed"},
                    {"label": ".: smoke", "lane": "candidate", "status": "unsupported"},
                ],
            },
            {
                "name": "stacksjs/b",
                "sha": SHA_B,  # Consumer source moved
                "checks": [
                    {"label": ".: build", "lane": "candidate", "status": "passed"},
                ],
            },
            {
                "name": "stacksjs/c",
                "sha": SHA_A,
                "checks": [],
            },
        ]
        diff = analyze.diff_runs(before, after)
        self.assertEqual(diff["shared_repositories"], 2)
        self.assertEqual(diff["added_repositories"], ["stacksjs/c"])
        self.assertEqual(diff["source_changed_repositories"], 1)
        self.assertEqual(len(diff["improved"]), 2)
        self.assertEqual(diff["controlled_improvements"], 1)
        self.assertEqual(len(diff["regressed"]), 1)
        self.assertEqual(diff["controlled_regressions"], 1)
        self.assertEqual(len(diff["newly_executed"]), 1)
        self.assertEqual(diff["newly_executed"][0]["label"], ".: test")
        self.assertEqual(len(diff["lost_execution"]), 1)
        self.assertEqual(diff["lost_execution"][0]["label"], ".: smoke")

    def test_merge_record_sets_combines_same_home_sha_and_rejects_mismatch(self):
        r1 = [{"repository": "pantry-pm/pantry", "home_sha": SHA_A, "checks": []}]
        r2 = [{"repository": "stacksjs/stx", "home_sha": SHA_A, "checks": []}]
        merged = analyze.merge_record_sets([r1, r2])
        self.assertEqual([r["repository"] for r in merged], ["pantry-pm/pantry", "stacksjs/stx"])

        r_other = [{"repository": "stacksjs/stacks", "home_sha": SHA_B, "checks": []}]
        with self.assertRaisesRegex(ValueError, "different Home revisions"):
            analyze.merge_record_sets([r1, r_other])

    def test_build_action_plan_ranks_by_bun_gaps_and_excludes_cascading_dist(self):
        analysis = {
            "taxonomy": {
                "top_signatures": [
                    {"signature": "unbuilt-dist:dist/index.js", "category": "unbuilt-dist", "label": "Missing build output (dist/)", "checks": 400, "repos": 8, "bun_passing_checks": 0, "sample_repos": ["a/b"]},
                    {"signature": "missing-api:Bun.build", "category": "missing-host-api", "label": "Missing Home/Node/Bun API", "checks": 300, "repos": 7, "bun_passing_checks": 13, "sample_repos": ["stacksjs/stx"]},
                    {"signature": "emitter:cannot-emit-module", "category": "syntax-parse", "label": "Syntax / parser / emitter error", "checks": 20, "repos": 6, "bun_passing_checks": 3, "sample_repos": ["stacksjs/dtsx"]},
                ]
            }
        }
        plan = analyze.build_action_plan(analysis)
        self.assertEqual([p["signature"] for p in plan], ["missing-api:Bun.build", "emitter:cannot-emit-module"])
        self.assertEqual(plan[0]["priority"], 1)
        self.assertEqual(plan[0]["bun_passing_gaps"], 13)
        md = analyze.format_action_plan_markdown(plan)
        self.assertIn("Ranked Home Engineering Action Plan", md)
        self.assertIn("missing-api:Bun.build", md)


if __name__ == "__main__":
    unittest.main()
