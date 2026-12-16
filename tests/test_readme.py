import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import update_readme as ur


class ReadmeCompatibilityTableTests(unittest.TestCase):
    def sample_snapshot(self, legacy=False):
        repo_source = "zig-utils/zig-js" if legacy else "home-lang/home"
        return {
            "generated_at": "2026-12-14T20:00:00+00:00",
            "inventory": {
                "generated_at": "2026-12-14",
                "activity_cutoff": "2024-12-14",
                "excluded_owners": ["meemalabs"],
                "selected": [
                    {"full_name": "stacksjs/stacks", "language": "TypeScript"},
                    {"full_name": "stacksjs/passing-lib", "language": "TypeScript"},
                    {"full_name": "pantry-pm/pantry", "language": "Zig"},
                    {"full_name": "stacksjs/unsupported-lib", "language": "TypeScript"},
                    {"full_name": "bughq/bughq-php", "language": "PHP"},
                    {"full_name": "home-lang/new-repo", "language": "TypeScript"},
                ],
            },
            "records": [
                {
                    "name": "stacksjs/stacks",
                    "status": "failed",
                    "sha": "1" * 40,
                    "home_sha": "a" * 40,
                    "engine_sha": "a" * 40,
                    "lanes": {"candidate": {"passed": 3, "failed": 2}, "reference": {"passed": 5}},
                    "source": {"repository": repo_source, "measured_at": "2026-12-14T18:00:00Z", "release_tag": "v0.2.0"},
                    "provenance": {"home_ref": "b" * 40} if legacy else {"home_sha": "a" * 40, "release_tag": "v0.2.0"},
                },
                {
                    "name": "stacksjs/passing-lib",
                    "status": "passed",
                    "sha": "2" * 40,
                    "home_sha": "a" * 40,
                    "engine_sha": "a" * 40,
                    "lanes": {"candidate": {"passed": 4}, "reference": {"passed": 4}},
                    "source": {"repository": repo_source, "measured_at": "2026-12-14T18:00:00Z"},
                    "provenance": {"home_ref": "b" * 40} if legacy else {"home_sha": "a" * 40},
                },
                {
                    "name": "pantry-pm/pantry",
                    "status": "native-only",
                    "sha": "3" * 40,
                    "home_sha": "a" * 40,
                    "engine_sha": "a" * 40,
                    "lanes": {"native-zig": {"passed": 2, "not-applicable": 1}},
                    "source": {"repository": repo_source, "measured_at": "2026-12-14T18:00:00Z"},
                    "provenance": {},
                },
                {
                    "name": "stacksjs/unsupported-lib",
                    "status": "unsupported",
                    "sha": "4" * 40,
                    "home_sha": "a" * 40,
                    "engine_sha": "a" * 40,
                    "lanes": {"candidate": {"unsupported": 2}},
                    "source": {"repository": repo_source, "measured_at": "2026-12-14T18:00:00Z"},
                    "provenance": {},
                },
                {
                    "name": "bughq/bughq-php",
                    "status": "not-applicable",
                    "sha": "5" * 40,
                    "home_sha": "a" * 40,
                    "engine_sha": "a" * 40,
                    "lanes": {"coverage": {"not-applicable": 1}},
                    "source": {"repository": repo_source, "measured_at": "2026-12-14T18:00:00Z"},
                    "provenance": {},
                },
            ],
        }

    def test_renders_every_selected_repo_with_accurate_checkmarks_and_percentages(self):
        section = ur.render_section(self.sample_snapshot(legacy=False))
        self.assertIn("Latest Home measurement", section)
        self.assertIn("release `v0.2.0`", section)
        self.assertIn("63.6%** (7 / 11 checks)", section)
        self.assertIn("| [stacksjs/passing-lib](https://github.com/stacksjs/passing-lib) | TypeScript | ✅ Passing | 100% | 4/4 | 4/4 |", section)
        self.assertIn("| [stacksjs/stacks](https://github.com/stacksjs/stacks) | TypeScript | 🟡 Partial | 60% | 3/5 | 5/5 |", section)
        self.assertIn("| [pantry-pm/pantry](https://github.com/pantry-pm/pantry) | Zig | ✅ Native Zig | 100% (Zig) | 2/2 Zig | — |", section)
        self.assertIn("| [stacksjs/unsupported-lib](https://github.com/stacksjs/unsupported-lib) | TypeScript | ⚠️ Unsupported | 0% | 0/2 | — |", section)
        self.assertIn("| [bughq/bughq-php](https://github.com/bughq/bughq-php) | PHP | ➖ N/A | — | No JS/TS/Zig consumer | — |", section)
        self.assertIn("| [home-lang/new-repo](https://github.com/home-lang/new-repo) | TypeScript | ⏳ Pending | — | Awaiting run | — |", section)

    def test_legacy_baseline_notice_and_deterministic_output(self):
        snap1 = self.sample_snapshot(legacy=True)
        snap2 = {**snap1, "generated_at": "2026-12-15T09:30:00+00:00"}
        s1 = ur.render_section(snap1)
        s2 = ur.render_section(snap2)
        self.assertIn("Baseline snapshot", s1)
        # Wall-clock snapshot.generated_at must not cause churn when measurements are unchanged.
        self.assertEqual(s1, s2)

    def test_renders_parity_and_top_blockers_when_check_evidence_present(self):
        snap = self.sample_snapshot(legacy=False)
        snap["records"][0]["checks"] = [
            {"label": ".: build", "lane": "candidate", "status": "passed", "home_invocations": 1},
            {"label": ".: build", "lane": "reference", "status": "passed"},
            {"label": ".: test", "lane": "candidate", "status": "failed", "diagnostic": "Cannot find module 'node:http2'"},
            {"label": ".: test", "lane": "reference", "status": "passed"},
        ]
        section = ur.render_section(snap)
        self.assertIn("Bun-passing parity (Home vs Reference Bun)", section)
        self.assertIn("**50.0%** (1 / 2 Bun-passing checks; 1 Home gaps", section)
        self.assertIn("### Top Ecosystem Blockers", section)
        self.assertIn("Missing Home/Node/Bun API", section)

    def test_update_readme_replaces_only_marker_block(self):
        template = f"# Title\n\n{ur.START_MARKER}\nold\n{ur.END_MARKER}\n\n## Footer\n"
        updated = ur.update_readme_text(template, "NEW CONTENT\n")
        self.assertEqual(updated, f"# Title\n\n{ur.START_MARKER}\nNEW CONTENT\n{ur.END_MARKER}\n\n## Footer\n")
        with self.assertRaises(ValueError):
            ur.update_readme_text("No markers here", "NEW")


if __name__ == "__main__":
    unittest.main()
