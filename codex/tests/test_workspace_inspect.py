"""Read-only explorer scope: no real HA files or privileged operations."""
import os
import subprocess
import runpy
import tempfile
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
api = runpy.run_path(str(ROOT / "rootfs/usr/local/bin/codex-workspace-inspect"))

class WorkspaceInspectTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / "custom_components"
        self.root.mkdir(mode=0o755)
        self.root.chmod(0o755)
        self.component = self.root / "sample"
        self.component.mkdir(mode=0o755)
        self.component.chmod(0o755)
        self.good = self.component / "card.js"
        self.good.write_text("export const value = 42;\n")
        self.good.chmod(0o644)
        self.secret = self.component / "secrets.yaml"
        self.secret.write_text("secret: fixture")
        self.secret.chmod(0o644)
        self.private = self.root / "owner"
        self.private.mkdir(mode=0o700)
        self.private.chmod(0o700)
        (self.private / "data.py").write_text("private fixture")
        self.outside = self.base / "outside.js"
        self.outside.write_text("outside")
        (self.component / "link.js").symlink_to(self.outside)
        os.link(self.outside, self.component / "hardlink.js")
        os.mkfifo(self.component / "pipe.js")
        self.binary = self.component / "binary.js"
        self.binary.write_bytes(b"a\x00b")
        self.binary.chmod(0o644)

    def test_listing_and_preview(self):
        with api["open_root"]("components", self.base) as root:
            names = [e["name"] for e in api["listing"](root)["entries"]]
            self.assertEqual(names, ["sample"])
            names = [e["name"] for e in api["listing"](root, "sample")["entries"]]
            self.assertIn("card.js", names)
            for name in ("secrets.yaml", "link.js", "hardlink.js", "pipe.js"):
                self.assertNotIn(name, names)
            self.assertEqual(api["preview"](root, "sample/card.js")["text"], "export const value = 42;\n")

    def test_preview_fails_closed(self):
        with api["open_root"]("components", self.base) as root:
            for path in ("../outside.js", "/etc/passwd", "sample/../sample/card.js", "sample/secrets.yaml",
                         "sample/link.js", "sample/hardlink.js", "sample/pipe.js", "sample/binary.js",
                         "owner/data.py", "sample/.hidden", "sample\\card.js"):
                with self.subTest(path=path), self.assertRaises((ValueError, OSError)):
                    api["preview"](root, path)

    def test_recent_and_bounded_text(self):
        large = self.component / "large.js"
        large.write_text("x" * (64 * 1024 - 1) + "ä" + "tail")
        large.chmod(0o644)
        with api["open_root"]("components", self.base) as root:
            data = api["preview"](root, "sample/large.js")
            self.assertTrue(data["truncated"])
            self.assertEqual(len(data["text"]), 64 * 1024 - 1)
            paths = [row["path"] for row in api["recent"](root)["entries"]]
            self.assertIn("sample/card.js", paths)
            self.assertNotIn("owner/data.py", paths)
            self.assertNotIn("sample/secrets.yaml", paths)
            self.assertNotIn("sample/link.js", paths)

    def test_root_symlink_is_rejected(self):
        (self.base / "www").symlink_to(self.component, target_is_directory=True)
        with self.assertRaises(OSError):
            with api["open_root"]("www", self.base):
                self.fail("symlink opened")

    def test_git_diff_read_only_without_external_driver(self):
        def git(*args):
            return subprocess.run(["git", "-C", str(self.component), *args], check=True,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        git("init", "-q")
        git("add", "card.js")
        git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "base")
        git("config", "diff.external", "/nonexistent/fail-if-executed")
        self.good.write_text("export const value = 43;\n")
        before = (self.component / ".git/index").read_bytes()
        with api["open_root"]("components", self.base) as root:
            data = api["diff"](root, "sample/card.js")
            self.assertIn("-export const value = 42;", data["text"])
            self.assertIn("+export const value = 43;", data["text"])
            self.assertEqual(data["comparison"], "HEAD_vs_working")
        self.assertEqual((self.component / ".git/index").read_bytes(), before)

if __name__ == "__main__":
    unittest.main()
