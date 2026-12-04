# Network Knight

**Real security logs. Recognizable computers. One monitoring dashboard.**

A Gannon University senior-design project built with **FastAPI, React and SQLite**, with rule-based alerts and an experimental Isolation Forest component.

## Start here — Beta 2 for Windows

### [Download Network Knight Beta 2](https://github.com/kosse001/SeniorDesign/raw/refs/heads/main/downloads/Network-Knight-Beta-2.zip)

**One ZIP includes the installer, required runtime, source code and instructions.** Use this download for testing the current build; GitHub's green **Code → Download ZIP** also includes historical releases and developer files.

## How to install

**Requirements:** Windows 10/11 x64 and a web browser. The installer includes Python, FastAPI, the built React dashboard and the required Isolation Forest libraries. No CMD, separate Python/Node installation or dependency download is needed for the included monitoring components.

1. Click the **Download Network Knight Beta 2** link above. Use this package instead of downloading the entire repository.
2. Right-click the downloaded ZIP and choose **Extract All**. Open the extracted folder.
3. Double-click **01 - INSTALL NETWORK KNIGHT** (type: **Application**). Windows may hide the `.exe` extension. Do not open the Python source files in Extras.
4. Follow the installer. Keep **Start monitoring automatically when I sign in to Windows** selected, then finish and open Network Knight.
5. For your main computer, choose **Central server + this computer's agent** in **Setup**.
6. Enter a company/lab name, choose an administrator username and a password of at least **12 characters**, and confirm the password. There is no shared default account.
7. Keep port **8787**. If an older server is already using it, choose **8788** or stop the older server first.
8. Click **Save setup and start monitoring**. Wait for the local agent to check in, then sign in with your new account when the browser opens.

If the browser does not open, check the status message in the Network Knight control window and select **Open dashboard** when available. The default local address is **http://127.0.0.1:8787/**; use your chosen port if you changed it.

This beta is unsigned. Follow your organization's software-approval process if Windows blocks installation; do not disable antivirus. The installed application is named **Network Knight Beta AI**, while this download is called **Beta 2**.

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

## How to use

1. **Open the app:** use the Network Knight desktop or Start menu shortcut. Select **Open dashboard** and sign in. You do not need to run the installer again.
2. **Check monitoring:** open **Agent health** as a dashboard administrator. Confirm the computer's identity, recent check-in and individual source status. Connected does not mean every source is readable.
3. **Find logs:** open **Event logs**, search for a message/account/action, and use the available filters to narrow the results. Expand an event to read its original evidence and check its device and timestamp.
4. **Choose your log view:** **All history** shows retained records; **This tab's session** limits the view to the current tab's session. Administrators can select **Start session from zero** to reset that view. Previous records remain in All history; this does not delete them.
5. **Investigate alerts:** open **Alerts** and select **Inspect evidence**. With analyst/admin access, use **Acknowledge** when you begin reviewing, **Resolve** when your investigation is complete, or **Reopen** if further work is needed. These buttons change the alert's workflow status; they do not repair the computer or turn antivirus back on.
6. **Check connections:** administrators can open **Network connections** to inspect the selected computer's active socket observations. These are snapshots, not packet capture or a complete browsing history.
7. **Stop or resume:** use **Stop monitoring** or **Start monitoring** in the native control window. Closing the browser or control window leaves monitoring running. Uncheck automatic startup if it should stay off after the next Windows sign-in.

Only real collected events appear. A new installation can initially be empty, and ordinary activity may not create alerts. If expected logs are missing, check source health before assuming the system is fully monitoring that source.

### Status and permissions

| Status or problem | What to do |
| --- | --- |
| Starting / Waiting | Allow startup to complete; check the server address, connection and certificate if it remains waiting. |
| Running | The agent has checked in. Review individual sources in Agent health as well. |
| Attention | Read the reported source or upload error; some monitoring may still work. |
| Error | Read the message and use **Open diagnostic log**, correct the setup and start again. |
| Stopped | Monitoring is off; saved records remain. Use **Start monitoring** to resume. |
| Windows Security source denied | Use **Restart with administrator access** when authorized, or ask the lab administrator for log-reading permission. |

Dashboard roles and Windows privileges are separate. Normal sign-in startup uses your Windows account permissions and does not silently elevate. Agent-health and connection-management screens require a dashboard administrator account. Viewer accounts cannot acknowledge or resolve alerts.

Data is retained under `%LOCALAPPDATA%\NetworkKnightBeta\Data`. Stop monitoring before backing up the entire folder. Uninstall preserves it. Keep this folder, its logs and enrollment credentials out of GitHub.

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
