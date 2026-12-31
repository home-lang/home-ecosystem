from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import local_run


class LocalRunTests(unittest.TestCase):
    def test_select_repositories_uses_priorities_and_rejects_unknown(self):
        inventory = {
            "selected": [
                {"full_name": "stacksjs/stacks", "sha": "a" * 40},
                {"full_name": "pantry-pm/pantry", "sha": "b" * 40},
                {"full_name": "stacksjs/stx", "sha": "c" * 40},
            ]
        }
        chosen = local_run.select_repositories(inventory, "", ["stacksjs/stacks", "pantry-pm/pantry"])
        self.assertEqual([r["full_name"] for r in chosen], ["stacksjs/stacks", "pantry-pm/pantry"])

        explicit = local_run.select_repositories(inventory, "stacksjs/stx, stacksjs/stx", [])
        self.assertEqual([r["full_name"] for r in explicit], ["stacksjs/stx"])

        with self.assertRaisesRegex(ValueError, "not in inventory.json"):
            local_run.select_repositories(inventory, "unknown/repo", [])

    def test_find_zig_matches_exact_pinned_version(self):
        with patch.object(Path, "exists", return_value=True), \
             patch.object(local_run, "zig_version_of", side_effect=["0.15.0", "0.17.0-dev.2163+89ff10d56"]):
            found, ver = local_run.find_zig("0.17.0-dev.2163+89ff10d56", explicit="relative/zig-old")
            self.assertIsNotNone(found)
            self.assertTrue(found.is_absolute())
            self.assertEqual(ver, "0.17.0-dev.2163+89ff10d56")

    def test_clear_zig_caches_removes_nested_zig_cache_dirs(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            cache = root / "home" / ".zig-cache" / "o" / "abc"
            cache.mkdir(parents=True)
            (cache / "artifact.o").write_bytes(b"data")
            keep = root / "home" / "zig-out" / "bin" / "home"
            keep.parent.mkdir(parents=True)
            keep.write_bytes(b"bin")
            local_run.clear_zig_caches(root)
            self.assertFalse((root / "home" / ".zig-cache").exists())
            self.assertTrue(keep.is_file())


if __name__ == "__main__":
    unittest.main()
