"""Pure-logic tests for config persistence and the settings form (no window needed)."""

import tempfile
import unittest
from pathlib import Path

import config


class _FakeVar:
    def __init__(self, value):
        self.value = value

    def get(self):
        return self.value


class _FakeEntry:
    def __init__(self, value):
        self.value = value

    def get(self):
        return self.value


class _FakeText:
    def get(self, *_args):
        return "you are a helpful assistant"


class TestConfig(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self._old_dir, self._old_file = config.CONFIG_DIR, config.CONFIG_FILE
        config.CONFIG_DIR = self.dir
        config.CONFIG_FILE = self.dir / "config.json"

    def tearDown(self):
        config.CONFIG_DIR, config.CONFIG_FILE = self._old_dir, self._old_file
        self.tmp.cleanup()

    def test_defaults_on_first_run(self):
        cfg = config.load()
        self.assertEqual(cfg["base_url"], "")
        self.assertEqual(cfg["size_height"], 200)
        self.assertTrue(cfg["check_updates"])

    def test_broken_json_falls_back_and_backs_up(self):
        config.CONFIG_FILE.write_text("{not json", encoding="utf-8")
        cfg = config.load()
        self.assertEqual(cfg["size_height"], 200)
        self.assertTrue((self.dir / "config.json.bak").exists())

    def test_non_dict_falls_back(self):
        config.CONFIG_FILE.write_text("[]", encoding="utf-8")
        cfg = config.load()
        self.assertIsInstance(cfg, dict)
        self.assertEqual(cfg["size_height"], 200)

    def test_save_roundtrip_and_atomic(self):
        cfg = config.load()
        cfg["base_url"] = "https://api.deepseek.com/v1"
        config.save(cfg)
        self.assertEqual(config.load()["base_url"], "https://api.deepseek.com/v1")
        self.assertFalse((self.dir / "config.json.tmp").exists())

    def test_collect_keeps_keys_the_panel_does_not_own(self):
        """H1: saving from settings must not revert plugins/character/termsSeen."""
        import settings
        cfg = config.load()
        cfg["plugins_enabled"] = ["clock"]
        cfg["character"] = "silver_wolf_cold"
        cfg["terms_seen"] = True
        config.save(cfg)

        panel = settings.SettingsPanel.__new__(settings.SettingsPanel)
        panel.cfg = config.load()          # a stale snapshot, as on a long-lived page
        panel.pet = None
        panel.url = _FakeEntry("https://api.deepseek.com/v1")
        panel.key = _FakeEntry("sk-test")
        panel.model = _FakeEntry("deepseek-chat")
        panel.prompt = _FakeText()
        panel.check_updates_var = _FakeVar(True)

        out = panel._collect()
        self.assertEqual(out["plugins_enabled"], ["clock"])
        self.assertEqual(out["character"], "silver_wolf_cold")
        self.assertTrue(out["terms_seen"])
        self.assertEqual(out["api_key"], "sk-test")


if __name__ == "__main__":
    unittest.main()
