# Network Knight

Cybersecurity monitoring senior design project at Gannon University, built with **FastAPI, React and SQLite**.

**Current runnable release: [AlphaBuild 4](network_knight_alphabuild4/).** It collects genuine operating-system events and protection observations, applies detection rules, and shows alerts with their supporting evidence. No simulated dashboard logs, shared default password or trained AI model are bundled.

## What changed in AlphaBuild 4

Compared with the earlier local Windows builds, this release adds:

- **Multiple-computer monitoring:** individual Windows and Linux agents with enrollment credentials, encrypted remote delivery, disk queues and retry deduplication. Remote computers can use a reachable private-network/VPN route; HTTPS setup is required.
- **Recognizable device names:** names such as “Emily's Laptop” appear with operating system, connection status and last contact. A unique enrollment ID and credential identify each device internally; the system does not rely on a user recognizing a MAC address.
- **Company accounts and permissions:** separate company data, sign-in, viewer/analyst/admin roles, and administrator-only management enforced by the backend. Windows elevation still controls OS log access.
- **Device health and response deadlines:** missed-contact, source-silence, collection-error and backlog reporting, recovery history, plus configurable acknowledgement/resolution deadlines. Dashboard escalation works locally; email requires SMTP configuration.
- **Improved investigation:** clearer log and alert screens, filters and paging, focused browser-session views, nondeleting administrator session resets, linked evidence, assignment, notes and distinct Acknowledge / Resolve / Reopen actions.
- **Evidence exchange and reports:** versioned normalized JSON import/export, explicitly labeled imported history, and plain-language reports with stated scope and limits.
- **Rule and AI workflows:** versioned detection rules, enable/disable controls, device scoping, backtesting and rollback; optional local Ollama explanations and scheduled rule proposals; a trainable normal-activity anomaly baseline with explicit activation and evaluation support.

**AI is optional and starts unconfigured.** No language model is installed by the build. Deterministic security rules operate without it. The implemented anomaly baseline uses median/MAD statistics; it is not a trained Isolation Forest or an evaluated threat classifier. Model selection, genuine labeled-data evaluation and real inference validation remain project work.

## Start the current build on Windows

1. Install Python 3.11 or 3.12 with the Windows Python launcher, then extract the repository.
2. If an older Network Knight server is using port 8787, stop that terminal with Ctrl+C. Keep its database.
3. Open `network_knight_alphabuild4/` and run **Start-Network-Knight.cmd**. Use **Run as administrator** for Windows Security log access. First setup needs internet to install Python dependencies.
4. On the first launch, create your company and administrator account in the terminal. Sign in at **http://127.0.0.1:8787/** when the browser opens.
5. Open **Devices** to check this computer's actual collection health. Keep the terminal open while monitoring.

The production React dashboard is included; Node.js is only needed to rebuild it. Dashboard admin access comes from your signed-in role, not from terminal elevation. Closing the browser does not stop monitoring. This release does not install a Windows boot service; start it again after a restart.

Read the [full setup guide](network_knight_alphabuild4/README.md) for second-computer enrollment, HTTPS/private-network configuration, Linux agents, separate collector controls, local AI, email and backups. AlphaBuild 4 uses a separate database and does not automatically migrate older evidence.

## Verification and remaining lab work

The release's [November 27, 2026 verification report](network_knight_alphabuild4/VERIFICATION.md) records **22 passing Python tests**, Windows parser checks, a production frontend build, seven authenticated browser screens and mobile layout checks. An isolated HTTPS test collected **154 genuine Windows events** and read real Defender/firewall state. Windows Security-channel access was denied under the test account and correctly reported as degraded.

These results do **not** establish a successful second-physical-computer or cross-network trial, real Linux journal collection, external email delivery, live language-model output quality, trained-model threat accuracy or the project's throughput/latency targets. Those need the configured lab and recorded acceptance results. This is a senior-design alpha, not a production-ready multi-company service.

For implementation details and the professor's requirements, see the [architecture and requirement mapping](network_knight_alphabuild4/ARCHITECTURE.md), [revised requirements (Word)](docs/planning/Network_Knight_Revised_Requirements.docx), and [team project tracker](docs/planning/PROJECT_TRACKER.md). The tracker retains the team's review statuses; publishing this build does not automatically mark those acceptance targets complete.

## Build versions

| Release | Scope |
| --- | --- |
| [AlphaBuild 4](network_knight_alphabuild4/) | Current release: enrolled agents, company access, health/SLA notifications, investigation, reports, rule management and optional AI integration. |
| [AlphaBuild 3](network_knight_alphabuild3/) | Earlier local Windows build with session logs, administrator-approved resets and workstation-lock detection. |
| [AlphaBuild 2](network_knight_alphabuild2/) | Unified startup, system status, notifications and saved component controls. |
| [AlphaBuild 1](network_knight_alphabuild1/) | Initial local monitoring release, preserved for reference. |

Earlier numbered builds are preserved unchanged. AlphaBuild 4 is the same release published in the personal project repository at commit `c0dca4943e270a5c0a9e91a1329e3285fd2be683`.

## Repository guide

| Location | Contents |
| --- | --- |
| [network_knight_alphabuild4/](network_knight_alphabuild4/) | Current source, launchers, agents, tests, built dashboard and operating instructions |
| [docs/](docs/) | Documentation index and historical project material |
| [docs/reports/](docs/reports/) | Reports, earlier professor FAQ and team guide |
| [docs/design/](docs/design/) | Earlier system design and diagrams |
| [docs/planning/](docs/planning/) | Project overview, revised requirements and team tracker |
| [assets/screenshots/](assets/screenshots/) | Historical demonstration screenshots |
| [archive/starters/](archive/starters/) | Original source/starter ZIPs |
| [archive/prototypes/](archive/prototypes/) | Earlier prototypes and placeholder files |

Historical reports, designs and screenshots may describe previous implementations or proposed features. Use the current release's README, architecture and verification report for implemented behavior. Keep local logs, databases, credentials, private certificate keys, environment files and installed dependencies out of GitHub.

## Team

Terrynn Armstrong · Arif Anik · Emily Koss · Tyler Thomas

Gannon University · CIS 457 – Senior Design
