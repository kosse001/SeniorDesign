# Beta 2 — December 4, 2026

Beta 2 packages the team's original AI beta from commit `685a52b` for easier installation and first-time use.

## Changed

- One Windows download with exactly three top-level items: a numbered installer, a short Start Here guide and an Extras folder.
- A native setup/status window replaces the need for end users to run separate CMD launchers.
- Bundled Python, pinned FastAPI/agent dependencies, React production assets and Isolation Forest dependencies, including the packages missing from the original beta's lock file.
- Server/local-agent and remote-agent configuration, with user-created administrator credentials and HTTPS verification for remote connections.
- Automatic monitoring at Windows sign-in, configurable from the installer/control window.
- Visible startup, connection, collector-permission and busy-port feedback; controls to open the dashboard, start/stop monitoring and read diagnostics.
- Separate program/data locations, duplicate-start protection, graceful shutdown and log-preserving upgrade/uninstall behavior.
- Restored favicon assets; organized developer source, source map, quick start, troubleshooting and verification documentation.

## Verification

43 backend/setup tests passed with the bundled runtime. The installed application was checked with real Windows collection, background startup, duplicate starts, busy-port handling, immediate stop, upgrade and uninstall. Archive validation confirms one installer, no nested ZIPs and a byte-for-byte match to the tested installer. See [the verification record](INSTALLER_VERIFICATION.md).

## Remaining work

Actual Windows sign-out/reboot, a fresh second computer and physical multi-computer HTTPS enrollment still need acceptance testing. Startup uses the signed-in user's permissions; this is not a boot-time service. The installer is unsigned.

This release improves installation and distribution; it does not fix every detection/model issue found in the original AI beta. Repeated socket observations can inflate burst alerts; score attribution and imported-history interactions need correction; model training/evaluation controls need further work. The browser telemetry receiving API is present, but no browser extension/proxy collector is bundled. AI accuracy is not established by the passing installation tests.
