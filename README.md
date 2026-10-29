# Network Knight

Local cybersecurity monitoring senior design project at Gannon University.

**Current runnable version: [network_knight_alphabuild1](network_knight_alphabuild1/).** This build uses FastAPI, React and SQLite to monitor actual Windows events and Microsoft Defender/Windows Firewall status. It contains no simulated dashboard data or log generators. AI assistance remains a future project direction.

## Start the current build

1. Open [the setup and operating instructions](network_knight_alphabuild1/README.md).
2. Install Python as described there, then run `Setup-Windows.cmd` inside `network_knight_alphabuild1/`.
3. Run `Start-Network-Knight.cmd` from that folder. Administrator access is generally needed for the Windows Security log.
4. Open http://127.0.0.1:8787/ and check Data Sources for collector health.

The built React dashboard is included. Node.js is only needed when rebuilding the frontend. See [verification results and limits](network_knight_alphabuild1/VERIFICATION.md).

## Repository guide

| Location | Contents |
| --- | --- |
| [network_knight_alphabuild1/](network_knight_alphabuild1/) | Current application, launchers, collectors, tests and built dashboard |
| [docs/reports/](docs/reports/) | Design reports, final report and team guide |
| [docs/design/](docs/design/) | Earlier system design document and diagrams in PNG/SVG formats |
| [docs/planning/](docs/planning/) | Original project overview, objectives and proposed roadmap |
| [assets/screenshots/](assets/screenshots/) | Earlier demonstration screenshots |
| [archive/starters/](archive/starters/) | Original source/starter ZIPs retained for reference |
| [archive/prototypes/](archive/prototypes/) | Earlier HTML and local-build placeholder files |

```text
SeniorDesign/
├── README.md
├── network_knight_alphabuild1/   # Current runnable system
├── docs/
│   ├── README.md
│   ├── reports/
│   ├── design/
│   │   └── diagrams/
│   └── planning/
├── assets/
│   └── screenshots/
└── archive/
    ├── README.md
    ├── starters/
    └── prototypes/
```

Reports, earlier designs, screenshots and starter archives may describe previous implementations or planned capabilities. For the behavior of the current build, use its own README and verification file. Local logs, databases, collector keys and installed dependencies must remain outside Git.

## Team

Terrynn Armstrong · Arif Anik · Emily Koss · Tyler Thomas

Gannon University · CIS 457 – Senior Design
