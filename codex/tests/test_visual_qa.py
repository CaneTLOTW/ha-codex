"""Visual QA transport tests: no HA, tokens, browser or network."""
import http.client
import json
import runpy
import struct
import tempfile
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
api = runpy.run_path(str(ROOT / "rootfs/usr/local/bin/codex-visual-qa"))
def jpeg(w, h):
    # Minimal SOF fixture; no assertion of visual decode/quality.
    return b"\xff\xd8\xff\xc0" + struct.pack(">HBHHB", 8, 8, h, w, 1) + b"\xff\xd9"
class Response:
    def __init__(self, data, status=200, mime="image/jpeg"):
        self.data, self.status, self.mime = data, status, mime
    def getheader(self, key):
        return self.mime if key == "Content-Type" else str(len(self.data)) if key == "Content-Length" else None
    def read(self, n):
        return self.data[:n]
class Connection:
    def __init__(self, response):
        self.response = response
        self.closed = False
        self.path = None
    def request(self, method, path, headers):
        assert method == "GET"
        self.path = path
    def getresponse(self):
        return self.response
    def close(self):
        self.closed = True
class VisualQATests(unittest.TestCase):
    def test_config_without_network(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "settings.json"
            for host, result in (("", "not_configured"), ("0f1cc410-puppet", "configured_not_probed"), ("evil.example", "invalid_host"), ("http://puppet:10000", "invalid_host")):
                p.write_text(json.dumps({"policy": "auto", "host": host}))
                self.assertEqual(api["settings"](p)["status"], result)
            p.write_text(json.dumps({"policy": "disabled", "host": "0f1cc410-puppet"}))
            self.assertEqual(api["settings"](p)["status"], "disabled")
    def test_capture_path_and_size(self):
        c = Connection(Response(jpeg(390, 844)))
        def factory(host, port, timeout):
            self.assertEqual((host, port, timeout), ("0f1cc410-puppet", 10000, 45))
            return c
        data = api["fetch_image"]("0f1cc410-puppet", "/dashboard/view", "mobile", 2000, factory)
        self.assertEqual(api["jpeg_size"](data), (390, 844))
        self.assertEqual(c.path, "/dashboard/view?viewport=390x844&format=jpeg&wait=2000")
        self.assertTrue(c.closed)
    def test_fail_closed(self):
        for route in ("https://evil.example/", "/dashboard/../settings", "/dashboard/view?theme=dark", "/dashboard/view#x"):
            with self.assertRaises(ValueError):
                api["fetch_image"]("puppet", route, "mobile", 2000)
        for response in (Response(jpeg(390, 844), 302), Response(b"html", mime="text/html"), Response(jpeg(320, 640)), Response(b"bad")):
            c = Connection(response)
            with self.assertRaises(ValueError):
                api["fetch_image"]("puppet", "/dashboard/view", "mobile", 2000, lambda *a, **k: c)
            self.assertTrue(c.closed)
    def test_batch_deduplication_and_no_silent_truncation(self):
        plan = api["capture_plan"](["/dash/one", "/dash/one", "/dash/two"], None, ["desktop", "mobile"])
        self.assertEqual(plan, [("/dash/one", "desktop"), ("/dash/one", "mobile"), ("/dash/two", "desktop"), ("/dash/two", "mobile")])
        with self.assertRaises(ValueError):
            api["capture_plan"](["/dash/a", "/dash/b", "/dash/c", "/dash/d"], None)
        with self.assertRaises(ValueError):
            api["capture_plan"](["/dash/../secret"], None)
        self.assertEqual(api["capture_plan"](["/dash/one"], ["narrow", "narrow"]), [("/dash/one", "narrow")])

    def test_batch_keeps_failed_capture_explicit_and_never_marks_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            plan = [("/dash/one", "desktop"), ("/dash/two", "mobile")]
            def fetch(host, route, profile, wait):
                if route.endswith("two"):
                    raise ValueError("fixture failure")
                return jpeg(1920, 1080)
            rows = api["capture_batch"]({"host": "puppet"}, plan, 1000, directory, fetch)
            self.assertEqual([r["status"] for r in rows], ["CAPTURED_NOT_INSPECTED", "BLOCKED"])
            self.assertEqual(rows[1]["route"], "/dash/two")
            self.assertEqual(len(list(directory.iterdir())), 1)
            self.assertEqual(Path(rows[0]["path"]).name, "01-desktop.jpg")

if __name__ == "__main__":
    unittest.main()
