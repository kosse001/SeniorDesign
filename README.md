# Network Knight

Cybersecurity monitoring senior design project at Gannon University, built with **FastAPI, React and SQLite**.

**Current runnable release: [AlphaBuild 5](network_knight_alphabuild5/).** One central dashboard receives real security logs, agent health and active network connections from individually enrolled computers. This build prepares an 8–9 computer closed-network lab. No simulated dashboard logs, shared default password or trained AI model are bundled.

## What changed in AlphaBuild 5

- **Admin agent-health dashboard:** view connected, delayed, disconnected and never-connected computers together. Last heartbeat, last log, queued records, collector errors and health history are separate, so a reachable computer is not mistaken for a fully working collector.
- **Recognizable machine identities:** give each computer a friendly name, unique asset tag, room and assigned person/team. Discovered hostname, IP, OS and agent version remain available. Logs, alerts and connection observations link to the authenticated enrollment; users do not need to recognize MAC addresses.
- **Active connections per computer:** an admin-only TCP/UDP view shows local/remote endpoints, process/PID when available, timestamps, stale/limited states and interface counters. This samples active sockets; it is not packet capture or a complete traffic history.
- **Independent heartbeats and network reads:** slow OS log queries do not block these loops. Contact is normally checked every 15 seconds plus request time; delayed begins at 45 seconds and disconnected at the configured deadline, 90 seconds by default.
- **Installation binding and replacement:** each agent keeps a persistent installation ID. Reuse of a credential by a different clean installation is rejected. An admin can replace an installation while preserving its evidence.
- **Closed-network setup:** target-specific offline package preparation, package-hash checks, no-index installation, HTTPS instructions and a restricted LAN firewall example. The new [closed-network guide](network_knight_alphabuild5/CLOSED_NETWORK.md) covers one server plus 8–9 agents, naming, upgrade and acceptance testing.

Alpha 5 retains Alpha 4's company-scoped viewer/analyst/admin accounts, persistent outboxes and retry deduplication, detection rules, health/response notifications, event/session browsing, investigation notes, reports, normalized evidence exchange and optional local AI workflows.

**AI remains optional and starts unconfigured.** Deterministic security rules operate without a model. The current anomaly baseline uses median/MAD statistics; it is not Isolation Forest. Model selection, genuine labeled-data evaluation and real inference validation remain project work.

## Start the current build on Windows

1. Install Python 3.11 or 3.12 with the Windows Python launcher, then extract the repository.
2. If an older Network Knight server uses port 8787, stop that terminal with Ctrl+C. Keep its data.
3. Open `network_knight_alphabuild5/` and run **Start-Network-Knight.cmd**. Use **Run as administrator** for Windows Security log access. A repository download needs internet once to install pinned Python dependencies.
4. On first launch, create your company and administrator account in the terminal. Sign in at **http://127.0.0.1:8787/** when the browser opens.
5. Open **Agent health** to check connection and collector status, then **Event logs**, **Alerts** or **Network connections**. Keep the terminal open while monitoring.

The production React dashboard is included; Node.js is only needed to rebuild it. Dashboard admin access comes from your signed-in role, not terminal elevation. Closing the browser does not stop monitoring. This build does not install a Windows boot service; start it again after a restart.

For multiple computers, follow the [closed-network setup guide](network_knight_alphabuild5/CLOSED_NETWORK.md). Run the full server on the central computer and **Configure-Agent.cmd / Start-Agent.cmd** on each remote endpoint. Each computer needs its own enrollment credential. Remote connections require verified HTTPS.

For disconnected installation, prepare a wheelhouse on an internet-connected staging computer with **Prepare-Offline-Bundle.cmd** or `tools/prepare_offline.py`, matching the target Python version and OS. Downloading this GitHub repository alone does not include the wheelhouse or Python installer. The locally verified offline package targeted **Windows x64 / Python 3.10**; the guide explains preparing other targets.

See the [full release README](network_knight_alphabuild5/README.md) for collector controls, Linux agents, optional AI, email and backups. A clean Alpha 5 starts empty. To retain Alpha 4 history, follow the explicit stopped-backup migration steps in the closed-network guide; older release folders remain unchanged.

## Verification and remaining lab work

The [December 2, 2026 verification report](network_knight_alphabuild5/VERIFICATION.md) records:

- **33 passing Python tests**, including access controls, device identity, migration, telemetry validation, offline setup and nine concurrent logical agents.
- **Nine logical agents / 180 isolated test events**, with separate authenticated ownership and contact status. Fixtures never populate the live dashboard.
- Windows source-mapping tests, a production React/TypeScript build, nine authenticated browser screens and six mobile layouts.
- **154 genuine Windows events and 401 real sockets** in the initial HTTPS verification observation. Socket counts naturally change over time. The unavailable Security channel was correctly reported as degraded.
- Clean offline server and agent installations using local packages. Python must be installed separately.

These checks do **not** establish an 8–9 physical-computer deployment, a real Linux journal collection run, external email delivery, live language-model output quality, trained-model threat accuracy or sustained throughput/latency targets. Physical lab acceptance remains required. This is a senior-design alpha, not a production-ready multi-company service.

For implementation details and the professor's requirements, see the [architecture and requirement mapping](network_knight_alphabuild5/ARCHITECTURE.md), [revised requirements (Word)](docs/planning/Network_Knight_Revised_Requirements.docx), and [team project tracker](docs/planning/PROJECT_TRACKER.md). Publishing a build does not automatically mark the team's acceptance targets complete.

## Build versions

| Release | Scope |
| --- | --- |
| [AlphaBuild 5](network_knight_alphabuild5/) | Current release: admin fleet health, friendly machine identities, active socket observations, independent heartbeats and closed-network/offline setup. |
| [AlphaBuild 4](network_knight_alphabuild4/) | Enrolled agents, company access, health/SLA notifications, investigation, reports, rule management and optional AI integration. |
| [AlphaBuild 3](network_knight_alphabuild3/) | Earlier local Windows build with session logs, administrator-approved resets and workstation-lock detection. |
| [AlphaBuild 2](network_knight_alphabuild2/) | Unified startup, system status, notifications and saved component controls. |
| [AlphaBuild 1](network_knight_alphabuild1/) | Initial local monitoring release, preserved for reference. |

Earlier numbered builds are preserved unchanged. AlphaBuild 4 matches the personal project repository release at commit `c0dca4943e270a5c0a9e91a1329e3285fd2be683`.

## Repository guide

| Location | Contents |
| --- | --- |
| [network_knight_alphabuild5/](network_knight_alphabuild5/) | Current source, launchers, agents, tests, built dashboard and operating instructions |
| [docs/](docs/) | Documentation index and historical project material |
| [docs/reports/](docs/reports/) | Reports, earlier professor FAQ and team guide |
| [docs/design/](docs/design/) | Earlier system design and diagrams |
| [docs/planning/](docs/planning/) | Project overview, revised requirements and team tracker |
| [assets/screenshots/](assets/screenshots/) | Historical demonstration screenshots |
| [archive/starters/](archive/starters/) | Original source/starter ZIPs |
| [archive/prototypes/](archive/prototypes/) | Earlier prototypes and placeholder files |

Historical reports, designs and screenshots may describe previous implementations or proposed features. Use the current release's README, architecture and verification report for implemented behavior. Keep local logs, databases, credentials, certificate keys, environment files and installed dependencies out of GitHub.

## Team

Terrynn Armstrong · Arif Anik · Emily Koss · Tyler Thomas

Gannon University · CIS 457 – Senior Design
