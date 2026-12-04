# Installer verification record

Build: Network Knight Beta AI, Windows Installer 1. Tested December 4, 2026.

## Passed

- Bundled Python 3.13.17 imports FastAPI, psutil and Isolation Forest dependencies without system Python or Node.js.
- All 43 backend/setup tests passed with the bundled runtime. Test fixtures use isolated temporary databases.
- Native launcher renders the setup fields correctly and its dependency check succeeds.
- Native background startup reaches a real local FastAPI server, verifies an agent heartbeat and exposes AI availability.
- Repeated startup keeps one monitoring host. Graceful stop preserves the database.
- Real Windows collection retains genuine events in an isolated verification database. Denied Security-channel access appears as a collector error, rather than healthy status.
- A busy port produces an actionable startup error without stopping the program holding that port.
- Restart works through the same background command used for sign-in startup.

## Lifecycle verification

- Installed the bundled application into an isolated workspace directory and successfully checked its installed dependencies.
- Verified that setup writes the exact quoted native background command to the Windows sign-in registry entry, then invoked that command successfully.
- Exercised native startup, real collector status, duplicate-start protection, busy-port handling, restart and graceful stop from the installed copy.
- Reinstalled over a running copy: setup stopped its background host before replacement and retained its database/accounts.
- Stopped immediately after startup, before dependency imports finished: the stop request was retained and no monitoring host was left running.
- Uninstalled the test copy: executable and test startup entry were removed, saved log database remained, and the existing production startup setting was unchanged.
- Lifecycle checks used a separate verification AppId and startup-entry name. No real Windows sign-out was needed and no existing Network Knight release was replaced.

## Limits

- No actual Windows sign-out/restart was performed on the user's computer. The sign-in command is exercised directly.
- A fresh Windows computer and physical multi-computer HTTPS enrollment remain acceptance tests for the team.
- Automatic startup runs with the signed-in user's permissions. It is not a boot-time Windows service and does not bypass administrator approval. Some Windows Security sources require elevation.
- The installer/launcher are unsigned beta artifacts. The official downloaded build tools have valid vendor signatures.
- Installation does not migrate older releases. Saved data is kept separately and is retained on uninstall.
- This packaging update does not correct the original AI beta's detection/model limitations or establish anomaly-detection accuracy.
