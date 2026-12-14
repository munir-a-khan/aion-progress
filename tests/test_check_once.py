"""No game or internet access. All character state is temporary."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/aion-snapshot/scripts"))
import check_once as once


class CheckTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "fake.db"
        db = patch.object(once.snapshot, "store_path", return_value=self.path)
        db.start()
        self.addCleanup(db.stop)
        self.cfg = {"url": "https://aion2.plaync.com/en-us/characters/1234/example%3D?region=naw",
                    "name": "Sample", "server": "Demo"}
        self.info = {"profile": dict(characterName="Sample", characterId="example=", serverId=1234,
                      serverName="Demo", regionName="Guild", characterLevel=17, combatPower=6207,
                      raceId=1, className="Chanter")}
        self.eq = {"equipment": {"equipmentList": [
            dict(name="Plain Staff", slotPosName="MainHand", enchantLevel=2),
            dict(name="Plain Greaves", slotPosName="Pants", enchantLevel=0)]},
            "skill": {"skillList": [
                dict(name="Onslaught", acquired=1, skillLevel=5, equip=0, needLevel=1),
                dict(name="Unavailable", acquired=0, skillLevel=1, needLevel=22),
                dict(name="Other", acquired=True, skillLevel=0)]}}

    def test_one_check_and_local_diff(self):
        with patch.object(once, "get_json", side_effect=[self.info, self.eq]) as get:
            result = once.check(self.cfg)
        self.assertEqual([call.args[0] for call in get.call_args_list], ["info", "equipment"])
        self.assertEqual(get.call_args_list[0].args[1], dict(serverId=1234, characterId="example=",
                                                         region="naw", lang="en-US"))
        self.assertEqual(result["skill_count"], 1)
        self.assertEqual(result["changes"]["skill.onslaught"], [None, 5])
        self.assertEqual(result["changes"]["gear.legs"], [None, "+0 Plain Greaves"])
        self.assertEqual(result["region"], "North America - West")
        self.assertNotIn("example=", json.dumps(result))
        self.assertNotIn("Guild", json.dumps(result))
        with patch.object(once, "get_json", side_effect=[self.info, self.eq]):
            self.assertEqual(once.check(self.cfg)["changes"], {})
        self.info["profile"]["combatPower"] += 12
        with patch.object(once, "get_json", return_value=self.info) as get:
            result = once.check(self.cfg, stats_only=True)
        self.assertEqual(get.call_count, 1)
        self.assertEqual(result["changes"], {"cp": [6207, 6219]})
        self.assertIsNone(result["skill_count"])

    def test_preview_and_display(self):
        with patch.object(once, "get_json", side_effect=[self.info, self.eq]):
            data = once.check(self.cfg, preview=True)
        self.assertFalse(self.path.exists())
        self.assertEqual(data["skills"], {"onslaught": 5})
        out = io.StringIO()
        with redirect_stdout(out):
            once.display(dict(data, changes={"level":[16,17]}))
        self.assertIn("16 -> 17", out.getvalue())

    def test_invalid_target_no_requests(self):
        for url in ("https://example.com", self.cfg["url"]+"&token=bad",
                    self.cfg["url"].replace("naw", "none"), self.cfg["url"].replace("https:", "http:")):
            with patch.object(once, "get_json") as get, self.assertRaises(ValueError):
                once.check({"url":url})
            get.assert_not_called()

    def test_wrong_character_stops_before_equipment(self):
        for field, wrong in (("characterName", "Other"), ("serverId", 4321), ("characterId", "wrong")):
            data = {"profile": dict(self.info["profile"], **{field: wrong})}
            with patch.object(once, "get_json", return_value=data) as get, self.assertRaises(ValueError):
                once.check(self.cfg)
            self.assertEqual(get.call_count, 1)
            self.assertFalse(self.path.exists())

    def test_partial_failure_cannot_change_snapshot(self):
        with patch.object(once, "get_json", side_effect=[self.info, self.eq]):
            once.check(self.cfg)
        old = self.path.read_bytes()
        self.info["profile"]["characterLevel"] += 1
        for error in (TimeoutError(), {}, {"equipment": {"equipmentList":[]}, "skill":{"skillList":[]}}):
            with patch.object(once, "get_json", side_effect=[self.info, error]) as get, \
                 self.assertRaises((TimeoutError, KeyError, ValueError)):
                once.check(self.cfg)
            self.assertEqual(get.call_count, 2)
            self.assertEqual(self.path.read_bytes(), old)

    def test_transport_does_not_retry_redirect_or_send_credentials(self):
        for status in (302, 403, 429, 503):
            with patch.object(once, "HTTPSConnection") as client, self.assertRaises(ValueError):
                conn = client.return_value
                conn.getresponse.return_value.__enter__.return_value.status = status
                once.get_json("info", once.target(self.cfg["url"]))
            conn.request.assert_called_once()
            args, kwargs = conn.request.call_args
            self.assertEqual(args[0], "GET")
            self.assertIn("characterId=example%3D", args[1])
            self.assertEqual(set(kwargs["headers"]), {"Accept", "User-Agent"})
            conn.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
