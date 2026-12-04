# Network Knight Beta 2

**Windows installer beta · FastAPI + React + SQLite · real device data only**

**[Download the complete Beta 2 package](https://github.com/kosse001/SeniorDesign/raw/refs/heads/main/downloads/Network-Knight-Beta-2.zip)** · **[Installation and troubleshooting](QUICK_START.md)** · **[What changed](CHANGELOG.md)**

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

## Add another computer

Install the same package on the additional computer and choose **Agent only**. Enter the central server's verified HTTPS address, that computer's own enrollment credential and its trusted CA file when required. First configure the central server for HTTPS sharing; each device needs a separate credential.

Follow the [step-by-step setup guide](QUICK_START.md#additional-computers-on-the-lab-network) and [closed-network reference](CLOSED_NETWORK.md). The packaged GUI is for Windows x64; the inherited Linux agent source requires its own deployment/testing.

## What this version adds

- Native setup and monitoring status, clear errors, start/stop controls and a dashboard shortcut.
- Monitoring at Windows sign-in, without a terminal window. This is not a Windows boot service.
- A complete pinned runtime, including the original AI beta's missing installation dependencies.
- Separate persistent data, safe shutdown, duplicate-start protection and log-preserving uninstall.
- A clean single-download layout and first-time-user instructions.

The installed name remains **Network Knight Beta AI**. Beta 2 is the distribution version. Existing older builds and their data are not automatically migrated. Saved packaged-app data lives under `%LOCALAPPDATA%\NetworkKnightBeta\Data`.

## Verification and limitations

The [verification record](INSTALLER_VERIFICATION.md) documents 43 passing tests and actual installed-app startup, collection, upgrade and uninstall checks. The startup command was tested directly; actual sign-out/reboot and a fresh physical multi-computer trial remain pending.

This is an unsigned beta for supervised testing. Some Windows Security sources require administrator permission; automatic startup does not silently elevate. Only real logs are collected. Optional Ollama models and a browser telemetry extension are not bundled. Installation tests do not establish detection accuracy, and [known original-beta detection/model issues](CHANGELOG.md#remaining-work) remain open.

## Source map

| Location | Purpose |
| --- | --- |
| `src/` | React screens and styling |
| `backend/` | FastAPI API, SQLite persistence, rules and AI processing |
| `backend/tests/` | Backend/setup checks |
| `agent/` | Collection, heartbeats and transmission |
| `desktop.py` | Packaged setup and monitoring host |
| `installer/` | Native launcher, installer, lifecycle checks and packaging |
| `public/`, `dist/` | Static assets and production dashboard |
| `tools/` | Developer utilities, certificates and verification |

Detailed architecture and the original beta additions are described in [ARCHITECTURE.md](ARCHITECTURE.md) and [BETA_AI.md](BETA_AI.md). Those inherited references may describe manual developer deployment; use the quick start for the packaged Windows build.

## Developer rebuild

End users should use the download above. Rebuilding requires Windows x64, Python with pip, the Windows .NET Framework C# compiler and Inno Setup. Official build-tool URLs and notices are in [THIRD_PARTY_NOTICES.txt](THIRD_PARTY_NOTICES.txt).

1. Extract the official Python 3.13.17 Windows x64 embedded runtime into `staging/runtime`, with `python.exe` directly in that folder.
2. Prepare portable Inno Setup 7.1.1 under `build-tools/inno`, with `ISCC.exe` directly in that folder.
3. Populate the embedded runtime and build from this project directory:

```powershell
python -m pip install --target staging/runtime/Lib/site-packages --platform win_amd64 --python-version 3.13 --implementation cp --abi cp313 --only-binary=:all: -r requirements-lock.txt
python installer/build.py
python installer/package_beta2.py
```

The packaging script produces `installer-output/Network Knight Beta 2.zip` and a copy under the parent workspace's `Releases/Beta 2` folder. It validates the archive layout and installer checksum, and excludes private/runtime files. A build manifest records dependency versions.

The React production files are included. After modifying `src/`, use Node.js 22.13 or newer, run `npm ci`, then `npm run build` before packaging. Rebuild packaging after documentation changes so the download stays current.

Run backend/setup checks with the prepared bundled runtime:

```powershell
staging\runtime\python.exe -m unittest discover -s backend/tests -v
```

`installer/verify_lifecycle.py` is a developer-only Windows installation/upgrade/uninstall check. Build its separate test installer first with `python installer/build.py --test`; it temporarily registers its own verification startup entry and collects real local events into an isolated folder. It is not the end-user installer.

Never commit local databases, logs, agent credentials, certificate private keys, installed dependencies or model files. Historical releases remain separately preserved in the repository.
