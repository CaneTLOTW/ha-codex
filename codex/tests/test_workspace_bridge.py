"""Workspace bridge requests and security invariants, no HA runtime needed."""
import json
import runpy
import socket
import unittest
from contextlib import contextmanager
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
API = runpy.run_path(str(ROOT / "rootfs/usr/local/bin/codex-workspace-server"))
ID = "a" * 32

@contextmanager
def open_root(scope):
    yield scope

class BridgeTests(unittest.TestCase):
    def test_strict_request_contract(self):
        inspector = {"open_root": open_root, "listing": lambda root, path: {"entries": [{"name": "x", "kind": "file"}]},
                     "preview": lambda root, path: {"text": "source"}, "recent": lambda root: {"entries": []}}
        request = {"id": ID, "root": "components", "op": "list", "path": ""}
        self.assertEqual(API["dispatch"](request, inspector)["id"], ID)
        self.assertEqual(API["dispatch"]({**request, "op": "preview", "path": "x.py"}, inspector)["text"], "source")
        for changed in ({"op": "write"}, {"root": "/etc"}, {"id": "bad"}, {"op": "recent", "path": "x"}, {"extra": "x"}):
            with self.assertRaises(ValueError):
                API["dispatch"]({**request, **changed}, inspector)

    def test_socket_read_limit_and_eof(self):
        a,b = socket.socketpair()
        with a,b:
            a.sendall(b"x"*4097)
            a.shutdown(socket.SHUT_WR)
            with self.assertRaises(ValueError):
                API["read_request"](b)
        a,b = socket.socketpair()
        with a,b:
            a.sendall(b'{}')
            a.shutdown(socket.SHUT_WR)
            self.assertEqual(API["read_request"](b), b'{}')

    def test_no_privileged_file_broker(self):
        start = (ROOT / "rootfs/usr/local/bin/codex-start").read_text()
        server = (ROOT / "rootfs/usr/local/bin/codex-workspace-server").read_text()
        patch = (ROOT / "ttyd-mobile-keys/ttyd-1.7.7-mobile-keys.patch").read_text()
        header = (ROOT / "ttyd-mobile-keys/codex-workspace.h").read_text()
        bridge = (ROOT / "ttyd-mobile-keys/apply-file-upload.py").read_text()
        self.assertIn("su-exec 22000:0 env -i", start)
        self.assertIn("socket.SO_PEERCRED", server)
        self.assertIn("socket.AF_UNIX", server)
        self.assertIn("if uid != 0:", server)
        self.assertNotIn("subprocess", server)
        self.assertIn("CODEX_WORKSPACE_REQ_MAX", header)
        self.assertIn("CODEX_WORKSPACE_RES_MAX", header)
        self.assertIn("deadline = codex_ws_now_ms() + 1000", header)
        self.assertIn("pss->process == NULL", bridge)
        self.assertIn("WORKSPACE_RESULT", bridge)
        self.assertIn("read-only workspace explorer", patch.lower())
        self.assertIn("workspaceRequest(root, op, path)", patch)
        self.assertNotIn("dangerouslySetInnerHTML", patch)

if __name__ == "__main__":
    unittest.main()
