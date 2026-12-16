"""Stable release channel and opt-in feature contracts."""
import unittest
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]

class StableChannelTests(unittest.TestCase):
    def test_identity_and_defaults(self):
        config = yaml.safe_load((ROOT / "config.yaml").read_text())
        self.assertEqual(config["name"], "Codex")
        self.assertEqual(config["panel_title"], "Codex")
        self.assertEqual(config["slug"], "codex")
        self.assertEqual(config["boot"], "auto")
        self.assertNotEqual(config.get("stage"), "experimental")
        self.assertRegex(config["version"], r"^\d+\.\d+\.\d+$")
        self.assertEqual(config["image"], "ghcr.io/canetlotw/ha-codex")
        self.assertEqual(set(config["arch"]), {"amd64", "aarch64"})
        self.assertEqual(config["ingress_port"], 7681)
        options = config["options"]
        self.assertIs(options["workspace_explorer_enabled"], False)
        self.assertFalse(options["voice_stt_provider"])
        self.assertEqual(options["visual_qa_policy"], "manual")
        self.assertEqual(options["visual_qa_setup"], "manual")
        self.assertFalse(options["visual_qa_puppet_host"])
        self.assertIs(options["visual_qa_escalate"], False)
        self.assertEqual(options["terminal_statusline"], "native")
        self.assertEqual(options["addons_access"], "read_only")
        self.assertEqual(options["codex_permissions"], "workspace")
        self.assertEqual(options["codex_approval_policy"], "on-request")
        self.assertEqual(options["app_configs_visibility"], "hidden_from_guidance")
        self.assertIs(options["remote_control_enabled"], False)
        self.assertIs(options["file_transfer_enabled"], False)

if __name__ == "__main__":
    unittest.main()
