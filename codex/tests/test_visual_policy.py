"""Policy, role and safe Puppet discovery regression tests (no live HA)."""
import json
import runpy
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BIN = ROOT / "rootfs/usr/local/bin"
api = runpy.run_path(str(BIN / "codex-visual-config"))
qa = runpy.run_path(str(BIN / "codex-visual-qa"))
merge = runpy.run_path(str(BIN / "codex-merge-config"))

class Response:
    status = 200
    def __init__(self, value):
        self.payload = json.dumps(value).encode()
    def read(self, n):
        return self.payload[:n]

class Connection:
    def __init__(self, value):
        self.response = Response(value)
        self.closed = False
        self.calls = []
    def request(self, method, path, headers):
        self.calls.append((method, path))
    def getresponse(self):
        return self.response
    def close(self):
        self.closed = True

class VisualPolicyTests(unittest.TestCase):
    def test_default_and_opt_out_never_contact_supervisor(self):
        def forbidden():
            raise AssertionError("token read")
        default = api["configure"]({}, token_reader=forbidden)
        self.assertEqual(default["policy"], "manual")
        self.assertEqual(default["setup"], "manual")
        self.assertEqual(default["reviewer"], "gpt-6-luna")
        self.assertEqual(default["effort"], "low")
        self.assertFalse(default["escalate"])
        disabled = api["configure"]({"visual_qa_policy": "disabled", "visual_qa_setup": "assisted"}, token_reader=forbidden)
        self.assertEqual(disabled["discovery"], "not_requested")
        self.assertEqual(api["policy"]({"visual_qa_escalate": "false"})["escalate"], False)

    def test_discovery_only_installed_inventory_and_exact_slug(self):
        for apps, expected in (
            ([{"slug": "other_puppet", "state": "started"}], "not_installed"),
            ([{"slug": "0f1cc410_puppet", "state": "started", "options": {"access_token": "do-not-export"}}], "installed_started"),
            ([{"slug": "0f1cc410_puppet", "state": "stopped"}], "installed_not_started"),
        ):
            c = Connection({"result": "ok", "data": {"addons": apps}})
            self.assertEqual(api["discover"]("fixture-secret", lambda *a, **k: c), expected)
            self.assertEqual(c.calls, [("GET", "/addons")])
            self.assertTrue(c.closed)

    def test_assisted_setup_preserves_explicit_host_and_does_not_start(self):
        for state, host in (("installed_started", "0f1cc410-puppet"), ("not_installed", ""), ("installed_not_started", "")):
            value = api["configure"]({"visual_qa_setup": "assisted"}, token_reader=lambda: "fixture", discovery=lambda _: state)
            self.assertEqual(value["host"], host)
            self.assertEqual(value["discovery"], state)
            self.assertIn("my.home-assistant.io", value["install_url"])
        value = api["configure"]({"visual_qa_setup": "detect", "visual_qa_puppet_host": "puppet"}, token_reader=lambda: "fixture", discovery=lambda _: "installed_started")
        self.assertEqual(value["host"], "puppet")
        value = api["configure"]({"visual_qa_setup": "detect", "visual_qa_puppet_host": "http://evil"}, token_reader=lambda: self.fail("unexpected discovery"))
        self.assertTrue(value["host_invalid"])

    def test_profile_and_role_config(self):
        value = api["policy"]({"visual_qa_profile": "economy", "visual_qa_reviewer": "gpt-5.6-luna", "visual_qa_effort": "medium"})
        self.assertEqual(value["viewports"], ["desktop", "mobile"])
        role = tomllib.loads(api["role_toml"](value))
        self.assertEqual(role["model"], "gpt-5.6-luna")
        self.assertEqual(role["model_reasoning_effort"], "medium")
        self.assertIn("view_image", role["developer_instructions"])
        self.assertNotIn("model", tomllib.loads(api["role_toml"](api["policy"]({"visual_qa_reviewer": "inherit"}))))
        self.assertNotIn("sandbox_mode", role)
        self.assertNotIn("approval_policy", role)

    def test_role_merge_removes_only_managed_role_on_disable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            managed = root / "mcp-servers.json"
            managed.write_text("[]")
            (root / "visual-qa-role.toml").write_text(api["role_toml"](api["policy"]({})))
            settings = root / "visual-qa.json"
            settings.write_text(json.dumps(api["policy"]({})))
            config = {"agents": {"default_subagent_model": "other", "custom": {"description": "existing"}}}
            metadata = {}
            merge["merge_visual_role"](config, metadata, managed)
            self.assertEqual(config["agents"]["ha_visual_qa"]["config_file"], str(root / "visual-qa-role.toml"))
            self.assertEqual(config["agents"]["default_subagent_model"], "other")
            merge["merge_visual_role"](config, metadata, managed)
            settings.write_text(json.dumps(api["policy"]({"visual_qa_policy": "disabled"})))
            merge["merge_visual_role"](config, metadata, managed)
            self.assertNotIn("ha_visual_qa", config["agents"])
            self.assertIn("custom", config["agents"])
            settings.write_text(json.dumps(api["policy"]({})))
            custom = {"description": "user role"}
            config["agents"]["ha_visual_qa"] = custom
            merge["merge_visual_role"](config, metadata, managed)
            self.assertEqual(config["agents"]["ha_visual_qa"], custom)
            settings.write_text(json.dumps(api["policy"]({"visual_qa_policy": "disabled"})))
            merge["merge_visual_role"](config, metadata, managed)
            self.assertEqual(config["agents"]["ha_visual_qa"], custom)

if __name__ == "__main__":
    unittest.main()
