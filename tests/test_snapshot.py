"""Run with python -m unittest discover -s tests. Temporary player data only."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/aion-snapshot/scripts/snapshot.py"


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.env = dict(os.environ, LOCALAPPDATA=tmp.name, XDG_DATA_HOME=tmp.name)

    def cli(self, *args, fail=False):
        cmd = [sys.executable, str(SCRIPT), *args]
        result = subprocess.run(cmd, env=self.env, capture_output=True, text=True)
        if fail:
            self.assertNotEqual(result.returncode, 0)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def save(self, *args, **opts):
        return self.cli("record", "--source", "player", "--date", "2025-01-01", *args, **opts)

    def test_empty_read_does_not_create_storage(self):
        self.cli("show", fail=True)
        self.assertFalse((self.folder / "AionProgress").exists())

    def test_scoped_changes_and_partial_updates(self):
        self.save("--level", "10", "--points", "2", "--gear", "weapon=Plain Staff", "--skill", "A=2")
        self.cli("record", "--source", "screenshot", "--date", "2025-01-02", "--skill", "A=3")
        self.assertEqual(self.cli("changes")["changes"], {"skill.a": [2, 3], "points": [2, None]})
        self.assertEqual(self.cli("show", "--group", "skill")["observations"],
                         {"2025-01-02 screenshot": {"skill": {"a": 3}}})
        self.assertEqual(self.cli("show")["observations"]["2025-01-01 player"],
                         {"gear": {"weapon": "Plain Staff"}, "stats": {"level": 10}})

    def test_zero_is_a_valid_balance(self):
        self.save("--points", "4")
        self.save("--level", "12", "--points", "0")
        self.assertEqual(self.cli("changes")["changes"]["points"], [4, 0])

    def test_unchanged_does_not_replace_diff(self):
        self.save("--skill", "A=4")
        self.assertEqual(self.save("--skill", "a=4")["changes"], {})
        self.assertEqual(self.cli("changes")["changes"], {"skill.a": [None, 4]})

    def test_characters_are_independent(self):
        self.save("--level", "9", "--server", "Example")
        self.save("--level", "13", "--server", "Other", fail=True)
        self.cli("--profile", "alt", "record", "--source", "profile", "--level", "2")
        self.assertEqual(self.cli("changes")["changes"]["level"][1], 9)
        self.assertEqual(self.cli("--profile", "alt", "changes")["changes"]["level"][1], 2)

    def test_bad_update_leaves_snapshot_intact(self):
        self.save("--level", "10", "--skill", "A=2")
        before = self.cli("show")
        for args in [("--level", "9"), ("--quest", "https://invalid.example/"),
                     ("--level", "11", "--skill", "B=0"), ("--points", "-1"),
                     ("--skill", "a=1", "--skill", "A=2"), ("--skill", "Test"),
                     ("--date", "2024-12-31", "--level", "11"), ("--level", "11", "--date", "2999-01-01")]:
            self.save(*args, fail=True)
        self.assertEqual(self.cli("show"), before)


if __name__ == "__main__":
    unittest.main()
