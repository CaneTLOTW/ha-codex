"""Regression guards for the native footer and mobile gesture routing."""
import json
import runpy
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATCH = ROOT / "ttyd-mobile-keys/ttyd-1.7.7-mobile-keys.patch"
MERGE = ROOT / "rootfs/usr/local/bin/codex-merge-config"

class TerminalInteractionTests(unittest.TestCase):
    def test_native_footer_preserves_user_preset(self):
        for initial, expected in (
            ("", None),
            ('[tui]\nstatus_line = []\n', []),
            ('[tui]\nstatus_line = ["model"]\n', ["model"]),
        ):
            with self.subTest(initial=initial), tempfile.TemporaryDirectory() as tmp:
                cfg = Path(tmp) / "config.toml"
                cfg.write_text(initial)
                for _ in range(2):
                    run = subprocess.run([sys.executable, str(MERGE), str(cfg), "gpt-5.6-sol", "false"], capture_output=True, text=True)
                    self.assertEqual(run.returncode, 0, run.stderr)
                    self.assertEqual(tomllib.loads(cfg.read_text()).get("tui", {}).get("status_line"), expected)

    def test_native_footer_app_presets_and_user_overrides(self):
        api = runpy.run_path(str(MERGE))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            managed = root / "mcp-servers.json"
            preset = root / "terminal-statusline.json"
            config, metadata = {}, {}
            def apply(mode):
                preset.write_text(json.dumps({"mode": mode}))
                api["merge_statusline"](config, metadata, managed)
            apply("compact")
            self.assertEqual(config["tui"]["status_line"], api["STATUSLINE_PRESETS"]["compact"])
            apply("extended")
            self.assertIn("task-progress", config["tui"]["status_line"])
            self.assertIn("thread-credits", config["tui"]["status_line"])
            self.assertIn("used-tokens", config["tui"]["status_line"])
            apply("native")
            self.assertNotIn("tui", config)
            apply("extended")
            config["tui"]["status_line"] = []
            apply("compact")
            self.assertEqual(config["tui"]["status_line"], [])
            apply("native")
            self.assertEqual(config["tui"]["status_line"], [])
            config["tui"] = {"status_line_provider": {"name": "custom"}}
            apply("extended")
            self.assertNotIn("status_line", config["tui"])
            self.assertEqual(config["tui"]["status_line_provider"], {"name": "custom"})

    def test_touch_is_continuous_not_page_key_input(self):
        patch = PATCH.read_text()
        move = patch.split("private continueTouchScroll(event: TouchEvent)")[1].split("private finishTouchScroll")[0]
        self.assertIn("scrollTouchRows(bounded", move)
        self.assertIn("event.defaultPrevented", move)
        self.assertIn("event.touches.length !== 1", move)
        self.assertIn("event.cancelable", move)
        self.assertNotIn("sendMobileKey", move)
        finish = patch.split("private finishTouchScroll()")[1].split("private cancelTouchScroll")[0]
        self.assertNotIn("sendMobileKey", finish)
        route = patch.split("public scrollTouchRows")[1].split("private register")[0]
        self.assertIn("enable-mouse-events", route)
        self.assertIn("buffer.type !== 'normal'", route)
        self.assertIn("terminal.scrollLines(lines)", route)
        self.assertIn("new WheelEvent('wheel'", route)
        self.assertNotIn("this.sendData", route)
        self.assertIn("touch-action: pan-x pinch-zoom", patch)
        self.assertIn("private installDesktopSelectionPreference()", patch)

    def test_explicit_clipboard_actions(self):
        patch = PATCH.read_text()
        self.assertNotIn('aria-label="Terminal workspace tools"', patch)
        materializer = (ROOT / "ttyd-mobile-keys/apply-file-upload.py").read_text()
        self.assertIn("this.renderVoiceButton(true)", materializer)
        self.assertIn("this.renderVoiceButton(false)", materializer)
        self.assertIn("this.state.workspaceEnabled && this.renderFilesButton", materializer)
        self.assertIn("const items = await clipboard.read();", patch)
        self.assertIn("Clipboard access blocked", patch)
        self.assertIn("this.xterm.pasteClipboardImage(blob)", patch)
        self.assertIn("Insert without Enter", patch)
        insert = patch.split("public insertClipboardText")[1].split("public touchRowHeight")[0]
        self.assertIn("bracketedPasteMode", insert)
        self.assertIn("Control characters are not allowed", insert)
        self.assertIn("Multiline/tab paste requires bracketed paste mode", insert)
        self.assertIn("this.sendData(bracketed", insert)
        image = (ROOT / "ttyd-mobile-keys/apply-image-paste.py").read_text()
        self.assertIn("await this.pasteClipboardImage(image)", image)
        self.assertIn("public async pasteClipboardImage(image: Blob)", image)
        self.assertIn("if (!this.imagePasteEnabled) return false", image)

    def test_voice_is_gesture_started_and_submission_is_explicit(self):
        patch = PATCH.read_text()
        self.assertIn("private recognitionConstructor()", patch)
        self.assertIn("webkitSpeechRecognition", patch)
        self.assertIn("Browser speech may be processed", patch)
        self.assertIn("up to 120 seconds", patch)
        self.assertIn("combined.slice(0, 16384)", patch)
        self.assertIn("engine.start()", patch)
        self.assertIn("active.stopping === 'send' && active.final && active.transcript", patch)
        self.assertIn("if (!session || session.stopping) return;", patch)
        self.assertIn("if (submit && !bracketed)", patch)
        self.assertIn("this.xterm.insertClipboardText(text, true)", patch)
        self.assertIn("<select value={voiceLanguage}", patch)
        self.assertIn("private voiceUnavailableReason(", patch)
        self.assertNotIn("!window.isSecureContext || !Recognition", patch)
        self.assertNotIn("disabled={voiceActive || !window.isSecureContext", patch)
        self.assertIn("onClick={this.startVoice} disabled={voiceActive}", patch)
        self.assertIn("this.cancelVoice();", patch)
        self.assertIn("readOnly={voiceActive}", patch)
        self.assertIn("disabled={!clipboardText || voiceActive}", patch)
        voice = patch.split("private startVoice()")[1].split("private async copyClipboardText")[0]
        self.assertNotIn("this.xterm.sendData", voice)
        self.assertNotIn("insertClipboardText(", voice)

    def test_mobile_detection_keeps_desktop_and_webkit_touch_paths_consistent(self):
        patch = PATCH.read_text()
        self.assertEqual(patch.count("const touchCapable = touchPoints > 0 || 'ontouchstart' in targetWindow || coarsePrimaryPointer;"), 2)
        self.assertEqual(patch.count("return touchCapable && (mobilePlatform || coarsePrimaryPointer);"), 2)
        self.assertIn("if (shouldUseNativeTouchSelection(window)) return;", patch)
        self.assertNotIn("if (touchPoints <= 0) return false;", patch)

if __name__ == "__main__":
    unittest.main()
