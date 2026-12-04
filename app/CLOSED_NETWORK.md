# Network Knight AlphaBuild 5 · closed-network lab setup

> **Beta 2 installer users:** start with the [current multi-computer setup steps](QUICK_START.md#additional-computers-on-the-lab-network). The manual Python/wheelhouse/CMD instructions below are inherited from Alpha 5; Beta 2 already bundles its runtime. The certificate and restricted-network guidance remains a developer reference.

Use one central server and one agent on every monitored computer. For **nine computers total**, the server's automatically started local agent plus eight remote agents gives nine entries. If the server is separate from the monitored lab, enroll all nine remote computers instead. No cloud service is required for collection, detection, sign-in or dashboard viewing.

```mermaid
flowchart LR
  A[Lab PC 01 · Windows agent] -->|HTTPS 8787: logs, heartbeat, sockets| S[Central PC · FastAPI]
  B[Lab PC 02 · Windows agent] -->|HTTPS 8787| S
  C[Lab PCs 03–09 · Windows/Linux agents] -->|HTTPS 8787| S
  L[Server's optional local agent] --> S
  S --> D[(SQLite: devices, logs, alerts, observations)]
  S --> R[React dashboard · signed-in administrator]
```

Agents initiate outbound connections. Only the central server needs an inbound port. A switched network does not automatically expose other computers' connections to the server; each enrolled agent reports its own socket observations. There is no packet capture or port scanning.

## 1. Prepare software before entering the disconnected lab

The supplied **Network_Knight_AlphaBuild5_Offline.zip** is for **64-bit Windows and Python 3.10**. Bring a matching offline Python installer; Python itself is not bundled. Install it with the Windows `py` launcher. Extract the ZIP separately on each computer to a normal local folder, for example `C:\NetworkKnight\network_knight_alphabuild5`. Do not run databases from OneDrive or a network share.

The wheelhouse contains pinned Python dependencies and a target/hash manifest. Startup checks matching Python and package hashes before installation. Offline installation uses `--no-index`; no package repository is contacted. React is already built, so Node.js is not needed on any lab machine.

For **Python 3.12**, prepare another bundle on an internet-connected staging computer using a clean source extraction (without a previous wheelhouse):

```powershell
py -3.12 tools/prepare_offline.py --python-version 3.12 --platform win_amd64 --output Network_Knight_Offline_Py312.zip
```

Use that same Python minor version on every target. Windows wheels cannot be installed on Linux: prepare Linux dependencies on a matching Linux distribution/architecture, and bring its Python, venv and systemd-journal prerequisites separately. The supplied offline ZIP was verified on Windows only. Linux collection still requires physical-host acceptance testing.

Bring Git for Windows (OpenSSL) to the **server only** if generating the lab certificate there. Alternatively generate certificates on your trusted server staging installation before disconnecting it. Never distribute the server's private keys with client packages.

## 2. Choose the server address and create HTTPS certificates

Reserve the server's LAN address through your lab router/DHCP administrator. The examples below use **192.168.10.10** and subnet **192.168.10.0/24**; replace both with your actual lab addresses. An IP reservation prevents agent configuration from breaking after reboot. Keep clocks synchronized to the same local time source.

In PowerShell inside the server build folder:

```powershell
py -3.10 bootstrap.py --offline --setup-only
py -3.10 tools/create_lab_certificate.py --hostname knight-lab --ip 192.168.10.10
```

For a different prepared Python bundle, substitute its version. The helper creates `certs/ca.pem`, `certs/server.pem`, and private key files, with a 180-day validity. It does not change firewall rules or trust stores. Keep `ca-key.pem` and `server-key.pem` private on the server; distribute **only ca.pem** to agents through your trusted team channel.

Allow the approved lab subnet to reach this server port, using elevated PowerShell on the **server**:

```powershell
New-NetFirewallRule -DisplayName 'Network Knight closed lab HTTPS' -Direction Inbound -Action Allow -Protocol TCP -LocalPort 8787 -RemoteAddress 192.168.10.0/24 -Profile Private
```

This example requires the lab connection to use the Private profile. On a managed Domain network, have the lab administrator apply the equivalent Domain-profile rule. Do not turn off the firewall. You can narrow `-RemoteAddress` to the nine specific client IPs. Agents need no inbound rule. Removal command:

```powershell
Remove-NetFirewallRule -DisplayName 'Network Knight closed lab HTTPS'
```

## 3. Start the central server

Run this command in an elevated terminal for access to the server's own Security log:

```powershell
.\Start-Network-Knight.cmd --offline --host 0.0.0.0 --hostname 192.168.10.10 --cert certs/server.pem --key certs/server-key.pem --ca certs/ca.pem
```

Create the company/admin account on first launch. Open **https://192.168.10.10:8787/**. For a browser to trust your verified lab CA, explicitly install the public CA in that Windows user's trust store:

```powershell
certutil -user -addstore Root .\certs\ca.pem
```

Trust only your lab's verified CA. Agents use the CA file directly and do not require this browser trust-store step. Certificate name or CA errors must be corrected; certificate verification is never disabled.

Keep the terminal and server computer running. Closing the browser does not stop collection. Reboot preserves all saved data, but this build does **not** install a Windows boot service: rerun the same server command after restart. To run a central server without collecting its own logs, append `--no-agent`.

## 4. Enroll each remote computer separately

1. Sign in as dashboard admin → **Devices → Enroll a computer**. Use a clear name such as `Emily's Lab PC`, choose Windows/Linux, and save its one-time credential securely.
2. Open **Agent health**, select that computer's name or Manage button, and set an asset tag (`LAB-PC-01`), room (`Cyber lab / Desk 1`) and assigned person/team. Repeat with `LAB-PC-02` through `LAB-PC-09`. Asset tags must be unique within your company's active enrollments.
3. On that Windows client, extract a clean offline ZIP. Copy the server's **public** `ca.pem` to `C:\NetworkKnight\ca.pem`.
4. Right-click **Configure-Agent.cmd → Run as administrator**. Enter `https://192.168.10.10:8787`, that computer's own credential, and `C:\NetworkKnight\ca.pem`. Input for the credential is hidden. This installs the agent dependency from the wheelhouse and immediately starts collection.
5. For later starts, run **Start-Agent.cmd** as administrator. Do not start the full Network Knight server on a client intended only as an agent.
6. Check its row on **Agent health**. Confirm the hostname/IP match the physical computer. Open **Logs** or **Connections** from that row to filter directly to it.

Never clone `agent-data`, the server data folder or `.venv` between machines. Each installation generates its own persistent ID. Its credential binds on its first identified heartbeat; another installation using that credential is rejected. A copied full disk image can also copy the installation ID: this is enrollment identification, not hardware attestation. Prepare clean installations before enrolling cloned lab machines.

IP/MAC addresses are supporting evidence, not the primary identity. DHCP, Wi-Fi adapters and MAC randomization can change them. The stable server-issued enrollment ID links every event and alert to its friendly name and asset tag. Renaming does not split its history. Do not place the name of a person in the event's `user` field unless the source actually reports that account.

## 5. Understand the status indicators

| Indicator | Meaning |
| --- | --- |
| Connected | An authenticated heartbeat arrived less than 45 seconds ago. |
| Check-in delayed | No fresh heartbeat for 45 seconds; the configured disconnect deadline has not elapsed. |
| Disconnected | Last heartbeat passed the deadline, 90 seconds by default. Background health checks create an alert/notification, normally within another 10 seconds; the dashboard refresh adds up to 4 seconds. |
| Not connected yet | No heartbeat has ever arrived. A never-connected enrollment also receives an offline health alert after its contact deadline. |
| Degraded / source error | Agent contact works, but a collector lacks permission, failed to read, or reports a limitation. |
| Paused | An admin paused collection or enabled maintenance. Heartbeats continue, so connection status is still meaningful. Maintenance suppresses health incident creation. |
| Quiet | Agent is reachable but an explicitly configured log-silence deadline expired. This can be normal inactivity. |
| Stale network snapshot | No sufficiently recent observation is available, the agent is disconnected, or collection was disabled. The last saved observation is shown with its timestamp. |

Heartbeats and network reads run in independent loops, with 15 seconds between attempts; request/OS time can add delay. Slow Windows log reads do not block these loops. Network snapshots contain up to 500 sockets per device, prioritize established/listening sockets when truncated, and show TCP/UDP, endpoints, PID and available process name. The table is paged at 100 records. Short-lived sockets between samples may be missed. Interface byte counters are cumulative and can reset on reboot; they are not per-process traffic measurements. Latest socket snapshots are persisted; old socket-by-socket histories are not retained. Aggregate snapshot counts are kept for 24 hours.

## 6. Upgrade from Alpha 4 safely

1. Stop the Alpha 4 server and all upgrading agents. Back up the entire `backend/fleet-data` directory, including any SQLite WAL/SHM files, while stopped.
2. Copy that server data directory into **Alpha 5's** `backend/fleet-data`. Do not copy `.venv` or `node_modules`.
3. Start Alpha 5 with the same hostname/TLS configuration (keep the server's certificates protected). It adds inventory fields/tables while preserving existing accounts, enrollments, event IDs, alerts and configuration. A clean Alpha 5 installation starts empty instead.
4. On each remote computer, retain/copy only **that computer's own** stopped `agent-data` directory into its Alpha 5 folder, then start the new agent. Upgraded agents report the additional identity, health and socket information. Alpha 4 agents can still send legacy heartbeats until an installation ID binds, but do not provide the new telemetry.
5. A reinstall with lost agent state needs **Agent health → Manage → Replace agent credential**, followed by Configure-Agent with the new credential. This preserves previous evidence and revokes the old installation's credential. Ordinary credential rotation preserves the installation binding.

Do not run two servers against the same SQLite directory. Rollback means stop Alpha 5 and restore the untouched Alpha 4 backup; do not assume a migrated database is backward compatible.

## 7. Demonstrate and accept the lab deployment

- Name all actual machines and verify their hostname/IP details. Search an asset tag and follow its Logs and Connections buttons.
- Leave protection enabled. Stop **one remote agent** with Ctrl+C. Show delayed, then disconnected, and its health alert. Restart it and show recovery while other rows remain connected.
- Open a legitimate local service or approved website from one lab machine and find its live connection/process on **Network connections**. On an isolated LAN, use your existing lab service; no external website is required.
- Disable only the Network **collector** in the admin panel. Show the disabled/stale snapshot while its agent remains connected. Re-enable it. This does not disable the computer's network adapter or firewall.
- Check permissions with a viewer account: Agent health and Network connections admin pages and their APIs must be denied. Windows elevation alone must not grant dashboard admin rights.
- Record OS versions, actual log permissions, event and receipt times, socket limitations, queue sizes and test results for all 8–9 physical machines. Nine concurrent logical agents passed automated tests, but a physical nine-computer deployment is not claimed as already tested.

No AI model or SMTP service is required for these demonstrations. Leave optional external integrations unconfigured in the disconnected lab unless an approved local service is available.
