# Network Knight

**Monitor real security logs, alerts and computer health from one dashboard.**

Network Knight is a Gannon University senior-design project built with FastAPI, React and SQLite. **Beta 2 is the current Windows installer build.**

## Start here

### [Download Network Knight Beta 2 for Windows](https://github.com/kosse001/SeniorDesign/raw/refs/heads/main/downloads/Network-Knight-Beta-2.zip)

One download includes the installer, its runtime and instructions. First-time users should use this link; **Code → Download ZIP** includes the development repository and all historical builds.

**[Setup and troubleshooting](app/QUICK_START.md)** · **[What's new](app/CHANGELOG.md)** · **[Test results and limitations](app/INSTALLER_VERIFICATION.md)**

## How to install

1. Download Beta 2 above. Right-click the ZIP → **Extract All**.
2. Open the extracted folder. Double-click **01 - INSTALL NETWORK KNIGHT** (type: Application; Windows may hide `.exe`).
3. Follow setup and keep **Start monitoring automatically when I sign in to Windows** selected.
4. Open Network Knight. Choose **Central server + this computer's agent**, enter your lab name, and create your administrator username and password (12+ characters).
5. Click **Save setup and start monitoring**. Sign in when the browser opens.

No CMD, separate Python or Node.js installation is required. If port 8787 is already occupied by an older server, choose 8788 during setup or stop the older server. Use **Open dashboard** in the control window if your browser does not open automatically. The default address is **http://127.0.0.1:8787/**.

Your extracted download has only three items:

```text
01 - INSTALL NETWORK KNIGHT.exe   Run this first
02 - START HERE.txt               Short setup instructions
Extras/                          Optional help and developer source
```

## How to use

1. Open **Network Knight** from the desktop or Start menu and select **Open dashboard**.
2. As a dashboard administrator, check **Agent health** for each computer's check-in and individual source status.
3. Use **Event logs** to search/filter real records. Choose **All history** or **This tab's session**; an administrator's session reset preserves history.
4. In **Alerts**, select **Inspect evidence**. Analysts/admins can **Acknowledge**, **Resolve** or **Reopen** alerts to track their investigation. These actions do not repair the computer.
5. Administrators can review **Network connections** for active socket observations. Use the control window to **Start monitoring** or **Stop monitoring**.

Closing the browser/control window leaves monitoring running. Automatic startup runs after Windows sign-in; uncheck it if you want monitoring to stay off at the next sign-in. A new installation may initially be empty: **no simulated events or default account are included**.

For complete controls, permissions and status messages, see **[How to use Beta 2](app/README.md#how-to-use)**.

## Which computers can use it?

| Computer | Current support |
| --- | --- |
| Windows 10/11 x64 | Beta 2 installer, local server and agent |
| Additional Windows computers | Install as **Agent only**, using a separate enrollment credential and the central server's verified HTTPS address |
| Mac | Can view a reachable dashboard in a browser; no macOS installer or macOS log collector is included |
| Linux | Agent source is available for manual deployment; the Windows installer does not apply and physical Linux acceptance testing remains pending |

For a lab deployment, start with the **[multi-computer setup guide](app/QUICK_START.md#additional-computers-on-the-lab-network)**. Give each device a friendly name and asset tag. Configure HTTPS and approved firewall access on the central server; setup does not do those steps automatically. Connection observations are not packet capture.

## Project folders

| Folder | Who it is for | What's inside |
| --- | --- | --- |
| **[downloads/](downloads/)** | Users and testers | The current Beta 2 ZIP and download instructions |
| **[app/](app/)** | Developers | Current Beta 2 source, tests, installer scripts and operating guides |
| **[docs/](docs/)** | Team and reviewers | Documentation index, design references, reports and project planning |
| **[archive/](archive/)** | Historical reference | Alpha 1–5, the original AI beta, older screenshots, prototypes and starters |

You do not need anything from **archive** to install Beta 2. Developers: start with the [app README](app/README.md) and [source map](app/SOURCE%20MAP.md).

## Beta status

Beta 2 improves installation, startup feedback and first-time usability. **43 backend/setup tests passed**, alongside installed-app startup, real Windows collection, upgrade and uninstall checks. See the [verification record](app/INSTALLER_VERIFICATION.md).

- This is an unsigned beta for supervised testing. Some Windows Security sources need administrator permission; dashboard roles and Windows privileges are separate. Automatic startup does not silently elevate or run as a boot-time service.
- Actual Windows sign-out/reboot, a fresh second computer and a physical multi-computer HTTPS deployment still need acceptance testing.
- Isolation Forest dependencies are bundled; detection accuracy and the [documented AI-beta issues](app/CHANGELOG.md#remaining-work) remain follow-up work. No browser telemetry extension/proxy or optional Ollama model is bundled.
- The installed application still displays **Network Knight Beta AI**. Saved data stays in `%LOCALAPPDATA%\NetworkKnightBeta\Data`; uninstall retains it. Stop monitoring before backing it up, and never upload private data or credentials to GitHub.

## Team

Terrynn Armstrong · Arif Anik · Emily Koss · Tyler Thomas

Gannon University · CIS 457 – Senior Design
