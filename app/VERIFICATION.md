# AlphaBuild 5 verification

Verification date: **December 2, 2026**. All test fixtures were isolated from live monitoring data.

## Passed

- **33 Python tests:** authenticated access; viewer/admin boundaries; tenant and evidence isolation; credential rotation; server-derived device identity; deduplication; session reset preserving records; alert status/assignment; offline/quiet/recovery/maintenance health; 19/20-alert SLA thresholds and exact deadline boundary; restart notification deduplication; normalized import/export validation and provenance; rule versions/scope/rollback; filtered report reconciliation; active-evidence retention; SMTP failure/backoff; AI evidence-reference validation/retry and remote-model rejection before evidence transmission; model training/calibration/held-out validation guards; Linux SSH parser; disk outbox restart/retry; protection initial/change/recovery behavior; bootstrap failure handling.
- **New fleet checks:** connection boundaries (45/90 seconds), paused-vs-disconnected distinction, admin-only health/socket endpoints, company isolation, asset-tag uniqueness, renamed evidence ownership, installation binding/replacement/revocation, telemetry bounds, socket paging/filtering/staleness/disable behavior, independent heartbeat during blocked collection and Alpha 4 schema migration.
- **Nine concurrent logical agents:** each sent a heartbeat, 20 isolated test events and one socket snapshot. The temporary database retained 180 events with nine distinct authenticated device IDs and nine connected rows. This does not establish nine physical machines or a sustained performance target.
- **Offline installation:** a clean extraction created its own virtual environment and installed all 19 pinned server packages from the Windows x64 / Python 3.10 wheelhouse using `--no-index`. Package-corruption and interpreter-mismatch guards were tested. Python itself must be installed separately.
- **Windows parser checks:** eight security mappings, retained SID evidence, rejection of those event numbers on unrelated Application channels.
- **Production React build and strict TypeScript check:** `npm run build` succeeded; 1,728 modules processed by Vite. Included production assets serve from FastAPI.
- **Headless Chrome:** sign-in; all nine screens; event expansion; session navigation; saving a friendly machine name/asset tag/location; alert investigation panel; report generation; six mobile layouts at 390px; no browser runtime errors and no horizontal overflow. Screenshots were inspected locally and are not published because they contain real evidence.
- **Real Windows ingestion over HTTPS:** an isolated server accepted 154 genuine local records with an empty remaining outbox. The first real network snapshot contained 401 sockets; later snapshots naturally changed with running processes. No test events were inserted into this verification dashboard. Defender and all three Windows Firewall profiles returned actual enabled status. The client trusted the generated lab CA and verified the HTTPS certificate.
- **Permission feedback:** the current standard Windows account could not read Security. The agent reported the error and the dashboard marked the device degraded rather than claiming full coverage. Other available Windows channels and protection reads worked outside the execution restriction.
- Frontend dependency installation reported no known npm audit findings at verification time. This is not a comprehensive security audit.

## Not established by these checks

- Two physical computers communicating across separate networks.
- A real Linux `journalctl` collection run; parser and queue behavior were unit-tested, but no general-purpose Linux test host was available.
- A real Windows Security event 4800 or manually disabling antivirus on this laptop. No security setting was weakened during verification.
- A trained model evaluated on genuine labeled held-out threat data, real Ollama generation quality or automatic AI candidate quality. The integration was tested with controlled model responses only, not fabricated dashboard logs.
- Real SMTP delivery to an external mailbox. Retry/error persistence was tested without sending messages.
- Target throughput of 10 events/sec across three devices, a 30-second display-latency target, durable storage sizing, or long-duration soak behavior.
- Boot-time installation, enterprise hardening, pen testing, MFA/SSO or arbitrary OS remediation.

## Lab acceptance checklist

1. Set up HTTPS/private routing using the README and enroll a second Windows device plus a Linux device. Confirm real sources/last-contact times and record exact OS/audit permissions.
2. Use two company accounts in separate browser profiles. Attempt cross-company reads/updates with known foreign IDs and verify denial without leakage.
3. Generate only authorized real lab activity. Verify account/IP fields against source records; missing values must stay unknown.
4. Disconnect an agent, collect real activity, reconnect, and compare queue/external IDs for duplicate-free delivery. Observe offline notification and recovery.
5. Configure a quiet-source deadline and distinguish connected-but-quiet from missing contact. Verify maintenance suppresses incident creation.
6. Observe a genuine workstation-lock or approved Defender-state alert and preserve the activity timeline. Restore protection immediately after any approved status demonstration.
7. Configure SMTP, trigger an actual allowed notification, and verify delivery plus failure/retry behavior with your mailbox.
8. Collect reviewed normal data, train/activate a candidate, then evaluate chronologically later real labeled windows. Report measured metrics, false alerts, misses and limitations; do not substitute unit-test fixtures for project results.
9. Run a scheduled local-model proposal cycle, inspect evidence/backtest, approve or reject, and demonstrate version rollback. Leave automatic activation off until its validation policy has been reviewed.
10. Measure three-device throughput/latency with synchronized clocks and record both event and receipt times. Document any collector/network gaps.

The exact commands and source-file responsibilities are in README.md and ARCHITECTURE.md. Existing alpha releases remain unchanged in their own folders.
