"""HA STT framing, provider contract and one-job isolation without live HA."""
import json
import runpy
import threading
import time
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
api = runpy.run_path(str(ROOT / "rootfs/usr/local/bin/codex-stt-server"))
ID = b"a"*32
OTHER = b"b"*32
AUDIO = b"\x00\x01"*20
LANG = b"de-DE"
INFO = {"languages": ["de", "en-US"], "formats": ["wav"], "codecs": ["pcm"],
        "sample_rates": [16000], "bit_rates": [16], "channels": [1]}
def submit(ident=ID, language=LANG, audio=AUDIO):
    return b"s" + ident + bytes([len(language)]) + language + audio

class STTTests(unittest.TestCase):
    def test_strict_pcm_and_job_frames(self):
        self.assertEqual(api["parse_request"](submit()), ("s", ID.decode(), "de-DE", AUDIO))
        self.assertEqual(api["parse_request"](b"p"+ID), ("p", ID.decode(), "", b""))
        for bad in (b"p"+ID+b"x", b"r"+ID, submit(b"g"*32), submit(language=b"de/../x"),
                    submit(audio=b"x"), submit(audio=b"x"*1920002), submit(audio=b"")):
            with self.subTest(length=len(bad)), self.assertRaises((ValueError, UnicodeError)):
                api["parse_request"](bad)

    def test_provider_format_and_language(self):
        self.assertEqual(api["select_language"](INFO, "de-DE"), "de")
        self.assertEqual(api["select_language"](INFO, "en_US"), "en-US")
        for info, lang in ((INFO, "fr"), ({**INFO, "sample_rates": [48000]}, "de"), ({**INFO, "languages": []}, "de")):
            with self.assertRaises(ValueError):
                api["select_language"](info, lang)

    def test_transcribe_uses_configured_provider_and_sanitizes_text(self):
        calls = []
        def fake(token, provider, method, audio=None, language=None):
            calls.append((provider, method, audio, language))
            return INFO if method == "GET" else {"result": "success", "text": "Test\x1b\nText"}
        self.assertEqual(api["transcribe"]("fixture-secret", "stt.whisper", "de-DE", AUDIO, fake), "Test  Text")
        self.assertEqual(calls, [("stt.whisper", "GET", None, None), ("stt.whisper", "POST", AUDIO, "de")])

    def test_fixed_http_target_and_no_redirect(self):
        class Response:
            status = 200
            def read(self, n):
                return json.dumps(INFO).encode()
        class Connection:
            def __init__(self):
                self.calls = []
                self.closed = False
            def request(self, method, path, body, headers):
                self.calls.append((method, path, body, headers))
            def getresponse(self):
                return Response()
            def close(self):
                self.closed = True
        c = Connection()
        def factory(host, port, timeout):
            self.assertEqual((host, port, timeout), ("supervisor", 80, 25))
            return c
        api["bounded_json"]("fixture-secret", "stt.whisper", "POST", AUDIO, "de", factory)
        method, path, body, headers = c.calls[0]
        self.assertEqual((method, path, body), ("POST", "/core/api/stt/stt.whisper", AUDIO))
        self.assertIn("sample_rate=16000", headers["X-Speech-Content"])
        self.assertTrue(c.closed)
        with self.assertRaises(ValueError):
            api["bounded_json"]("fixture-secret", "http://example.invalid", "GET", factory=factory)

    def test_single_job_and_cancel_without_losing_other_result(self):
        entered, release = threading.Event(), threading.Event()
        def worker(language, audio):
            entered.set()
            release.wait(2)
            return "fixture"
        manager = api["JobManager"](worker)
        self.assertEqual(manager.request(submit())["status"], "pending")
        self.assertTrue(entered.wait(1))
        self.assertEqual(manager.request(submit(OTHER))["status"], "busy")
        self.assertEqual(manager.request(b"p"+OTHER)["status"], "unknown")
        self.assertEqual(manager.request(b"c"+ID)["status"], "cancelled")
        release.set()
        result = {"status": "pending"}
        for _ in range(50):
            result = manager.request(b"p"+ID)
            if result["status"] != "pending":
                break
            time.sleep(.01)
        self.assertEqual(result["status"], "cancelled")
        self.assertEqual(result["text"], "")
        self.assertEqual(manager.request(b"p"+ID)["status"], "unknown")

    def test_explicit_upload_and_private_broker(self):
        patch = (ROOT / "ttyd-mobile-keys/ttyd-1.7.7-mobile-keys.patch").read_text()
        start = (ROOT / "rootfs/usr/local/bin/codex-start").read_text()
        self.assertIn("Audio has not been sent", patch)
        self.assertIn("Transcribe in HA", patch)
        self.assertIn("this.xterm.sttRequest('s'", patch)
        record = patch.split("private async startHARecording()")[1].split("private async transcribeHARecording()")[0]
        self.assertNotIn("sttRequest('s'", record)
        self.assertIn("env -i PATH=/usr/local/bin:/usr/bin:/bin /usr/local/bin/python3 -I /usr/local/bin/codex-stt-server", start)
        self.assertIn("voice_stt_provider", start)

if __name__ == "__main__":
    unittest.main()
