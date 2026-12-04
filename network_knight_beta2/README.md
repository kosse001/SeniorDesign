# Network Knight Beta 2

**Windows installer beta · FastAPI + React + SQLite · real device data only**

**[Download the complete Beta 2 package](https://github.com/kosse001/SeniorDesign/raw/refs/heads/main/downloads/Network-Knight-Beta-2.zip)** · **[Installation and troubleshooting](QUICK_START.md)** · **[What changed](CHANGELOG.md)**

## For users

Download the package, choose **Extract All**, and run **01 - INSTALL NETWORK KNIGHT.exe**. Keep automatic startup at Windows sign-in selected. Open Network Knight, choose **Central server + this computer's agent**, create your administrator account and select **Save setup and start monitoring**. The browser opens after the agent checks in.

The installer bundles the required Python runtime, FastAPI, built React dashboard and Isolation Forest libraries. End users do not need CMD, Python, Node.js or developer tools. In the extracted ZIP, **Extras** holds optional help and developer source files.

For another computer, install the same package in **Agent only** mode and use its own enrollment credential plus your central server's verified HTTPS address. See the [quick start](QUICK_START.md) and [closed-network reference](CLOSED_NETWORK.md). The packaged GUI is for Windows x64; the inherited Linux agent source requires its own deployment/testing.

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
