# Browser upload acceptance — current release

Use installed Stable 0.5.4 or Deployment 0.5.4-dev.2; record channel, browser/OS and result. Only disposable non-sensitive test files. No restart or option changes for this routine check.

## Already operator-confirmed
- Windows Firefox screenshot paste (historical acceptance).
- iPhone image/file selection (historical acceptance).
- Browser file upload and desktop selection auto-scroll (operator confirmation 2026-11-29; exact per-case coverage not claimed).

## Short practical checklist
- [ ] Desktop: Ctrl+V screenshot in active Codex TUI; ask Codex to describe a harmless image, then paste normal text. No duplicate prompt or accidental Enter.
- [ ] Desktop: upload a TXT and PDF/ZIP through the paperclip/upload dock; verify inserted paths and actual contents.
- [ ] Desktop: choose nested folder (including spaces in names); verify structure; try drag/drop; cancel once.
- [ ] iPhone: one tap on paperclip opens native picker; upload harmless image and file, cancel, reopen; keyboard and toolbar usable in portrait.
- [ ] Desktop/iPhone: repeat a transfer, reconnect normally; existing session and input remain usable.
- [ ] Limits: optionally try >10 MiB single dummy file and >24 small dummy files; expect rejection/clear feedback; no partial unsafe overwrite.

## Separate technical checks if needed
Use existing CI evidence for path validation, no-follow/overwrite, private 0600 files/0700 dirs and limits; do not attempt adversarial paths against live data. If a discrepancy occurs, record sanitized error, actual platform and exact repro. Clipboard/transfer-disabled option, legacy trzsz, app-config RO fixture, Android native selection and external disk remain distinct scopes; do not restart a productive App just for this checklist. Uploads persist; remove only your own disposable test files when safe. No personal content, tokens, or ingress URLs in GitHub.

Tracker: [#57](https://github.com/CaneTLOTW/ha-codex/issues/57). Legacy transport/RO mount: [#51](https://github.com/CaneTLOTW/ha-codex/issues/51).
