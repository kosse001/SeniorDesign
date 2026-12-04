# Network Knight

**Real security logs. Recognizable computers. One monitoring dashboard.**

A Gannon University senior-design project built with **FastAPI, React and SQLite**, with rule-based alerts and an experimental Isolation Forest component.

## Start here — Beta 2 for Windows

### [Download Network Knight Beta 2](https://github.com/kosse001/SeniorDesign/raw/refs/heads/main/downloads/Network-Knight-Beta-2.zip)

**One ZIP includes the installer, required runtime, source code and instructions.** Use this download for testing the current build; GitHub's green **Code → Download ZIP** also includes historical releases and developer files.

1. Download the Beta 2 ZIP above. Right-click it and choose **Extract All**.
2. Open the extracted folder and run **01 - INSTALL NETWORK KNIGHT** (type: Application).
3. Keep **Start monitoring automatically when I sign in to Windows** selected. Finish setup and open Network Knight.
4. Choose **Central server + this computer's agent**. Enter your lab name, create your administrator username/password, and click **Save setup and start monitoring**.
5. Sign in when the browser opens. Start with **Agent health**, then **Event logs**, **Alerts** and **Network connections**.

**[Full setup and troubleshooting](network_knight_beta2/QUICK_START.md)** · **[What changed](network_knight_beta2/CHANGELOG.md)** · **[Verification record](network_knight_beta2/INSTALLER_VERIFICATION.md)**

After extraction, there are only three top-level items:

```text
01 - INSTALL NETWORK KNIGHT.exe   ← Run this to install
02 - START HERE.txt               ← Short instructions
Extras/                          ← Optional help and developer source
```

No CMD, separate Python or Node.js installation is required. The installer includes Python, the FastAPI server, the built React dashboard and Isolation Forest dependencies. The native application is named **Network Knight Beta AI**; **Beta 2** identifies this packaged release.

## What changed in Beta 2

- **Simpler installation:** one self-contained Windows installer and one clearly organized download.
- **Visible monitoring status:** a native control window shows startup, connection and collector errors, plus dashboard, start/stop and diagnostic-log controls.
- **Automatic sign-in startup:** monitoring starts in the background when the user signs in, without keeping a terminal open.
- **Complete dependencies:** fixes the original beta's missing Isolation Forest installation dependencies and includes the built React dashboard.
- **Safer lifecycle:** duplicate-start protection, busy-port feedback, graceful shutdown and upgrade/uninstall behavior that preserves saved logs.
- **Clear instructions:** separate guidance for first-time users, additional computers, troubleshooting and developers.

Beta 2 builds on the team's AI beta at commit `685a52b`. It retains real Windows collection, enrolled device identities, agent health, active connection observations, alerts, persistent history and the existing AI components. **No simulated dashboard data, shared default password or pretrained threat model is bundled.** Optional Ollama models are a separate installation.

## Using it day to day

Open **Network Knight** from the desktop or Start menu to check status or open the dashboard. Closing the browser/control window leaves monitoring running. Select **Stop monitoring** to stop it; uncheck automatic startup if it should stay off after the next sign-in.

The default local dashboard is **http://127.0.0.1:8787/**. If an older server already occupies that port, choose **8788** during setup or stop the older server first. The control window's **Open dashboard** button uses your configured address.

Windows access and dashboard roles are separate. Some Windows Security logs require administrator permission; normal sign-in startup does not silently elevate. Read source health and use **Restart with administrator access** when authorized. A connected agent can still have unavailable sources.

Data is kept under `%LOCALAPPDATA%\NetworkKnightBeta\Data`. Stop monitoring before backing up this entire folder. Uninstall preserves it; older Alpha/Beta folders are not automatically migrated. Never upload this folder or device credentials to GitHub.

## Monitoring other computers

Use one central server and enroll each additional computer separately. Give devices friendly names and asset tags so users can identify them without recognizing MAC addresses.

On the central server, configure HTTPS sharing with the lab's server certificate, private key and trusted CA. Install the same package on each additional Windows computer in **Agent only** mode, with the central server's HTTPS address and that computer's own credential. Then verify device identity, connection and source health from the central dashboard.

Follow the **[multi-computer setup steps](network_knight_beta2/QUICK_START.md#additional-computers-on-the-lab-network)** and **[closed-network reference](network_knight_beta2/CLOSED_NETWORK.md)**. Localhost is not a remote server address. Setup does not automatically change firewall rules or certificate trust stores. Active connections are sampled sockets, not packet capture.

## Tested behavior and remaining work

The [verification record](network_knight_beta2/INSTALLER_VERIFICATION.md) documents **43 passing backend/setup tests** and installed-app checks for real Windows collection, startup, duplicate launches, a busy port, graceful/immediate stop, upgrade and uninstall. The archive is checked for its clean three-item layout and an installer checksum matching the tested executable.

This is a **beta for supervised testing**, with a much simpler first-time experience. It is not yet a production security product:

- The installer is unsigned. Actual Windows sign-out/reboot, a fresh second computer and a physical multi-computer HTTPS deployment still need acceptance testing.
- Automatic startup runs after user sign-in, with that user's permissions; it is not a boot-time Windows service.
- Bundling Isolation Forest does not establish its detection accuracy. Original-beta issues involving repeated socket observations, score attribution, historical-event interactions and training controls remain [documented follow-up work](network_knight_beta2/CHANGELOG.md#remaining-work).
- A browser telemetry receiving API exists, but no browser extension/proxy collector is bundled. Socket observations alone do not provide full browsing URLs or TLS-warning evidence.

## Source and older releases

| Location | Purpose |
| --- | --- |
| [downloads/](downloads/) | Current user-facing Beta 2 download and its checksum |
| [network_knight_beta2/](network_knight_beta2/) | Current source, tests, installer code and documentation |
| [Original AI beta ZIP](Network_Knight_BETA-AI.zip) | Teammate's original AI beta, preserved unchanged |
| [Alpha 5](network_knight_alphabuild5/) | Earlier fleet-health, machine-identity and active-connection build |
| [Alpha 4](network_knight_alphabuild4/) | Earlier multi-device, company-access and response-management build |
| [Alpha 3](network_knight_alphabuild3/) · [Alpha 2](network_knight_alphabuild2/) · [Alpha 1](network_knight_alphabuild1/) | Earlier local monitoring releases |
| [docs/](docs/) | Historical reports, design documents and project planning |
| [assets/screenshots/](assets/screenshots/) · [archive/](archive/) | Earlier screenshots, prototypes and starters |

Developers: start with the **[Beta 2 source README](network_knight_beta2/README.md)** and **[source map](network_knight_beta2/SOURCE%20MAP.md)**. Existing historical releases are preserved. Historical reports may describe previous behavior or proposed functionality; use Beta 2's quick start and verification record for this build.

## Team

Terrynn Armstrong · Arif Anik · Emily Koss · Tyler Thomas

Gannon University · CIS 457 – Senior Design
