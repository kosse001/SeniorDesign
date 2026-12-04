import React, { useState } from "react";
import {
  Monitor,
  Activity,
  Wifi,
  ScrollText,
  Settings,
  AlertTriangle,
} from "lucide-react";
import {
  api,
  useData,
  Badge,
  DataError,
  Empty,
  when,
  Json,
  Item,
  Action,
} from "./Fleet";

export function Machine({
  machine,
  fallback,
}: {
  machine?: Item | null;
  fallback?: string;
}) {
  return (
    <span className="machine-label">
      <Monitor size={16} />
      <strong>{machine?.name || fallback || "Unassigned machine"}</strong>
      {machine && (
        <span>
          {machine.asset_tag || machine.code}
          {machine.location ? " · " + machine.location : ""}
        </span>
      )}
    </span>
  );
}
const addresses = (d: Item) =>
  d.metadata?.interfaces
    ?.filter((i: Item) => i.up)
    .flatMap((i: Item) => i.ips)
    .filter((ip: string) => ip !== "127.0.0.1" && ip !== "::1")
    .sort(
      (a: string, b: string) =>
        Number(a.includes(":")) - Number(b.includes(":")),
    ) || [];
const needsReview = (d: Item) =>
  ["delayed", "disconnected", "waiting"].includes(d.connection) ||
  ["degraded", "backlog", "quiet", "offline"].includes(d.collection) ||
  Object.values(d.components || {}).some((c: any) =>
    ["error", "limited"].includes(c.status),
  );

export function FleetHealth({
  revision,
  act,
  onLogs,
  onNetwork,
}: {
  revision: number;
  act: Action;
  onLogs: (d: string) => void;
  onNetwork: (d: string) => void;
}) {
  const { data, error } = useData("/fleet-health", revision);
  const [search, setSearch] = useState(""),
    [status, setStatus] = useState(""),
    [issues, setIssues] = useState(false),
    [selected, setSelected] = useState(""),
    [credential, setCredential] = useState<Item | null>(null);
  const all: Item[] = data?.devices || [];
  const rows = all.filter(
    (d) =>
      (status ? d.connection === status : !d.retired) &&
      (!issues || needsReview(d)) &&
      [
        d.name,
        d.asset_tag,
        d.location,
        d.assigned_to,
        d.code,
        d.metadata?.hostname,
        ...addresses(d),
      ]
        .join(" ")
        .toLowerCase()
        .includes(search.toLowerCase()),
  );
  const device = all.find((d) => d.id === selected);
  return (
    <>
      <p className="intro">
        Your lab at a glance. Connection tells you whether the agent is checking
        in. Collector health tells you whether it can actually read its sources.
      </p>
      <DataError error={error} />
      <div className="fleet-stats">
        {[
          ["connected", "Connected"],
          ["delayed", "Check-in delayed"],
          ["disconnected", "Disconnected"],
          ["waiting", "Not connected yet"],
        ].map(([key, title]) => (
          <button
            key={key}
            className={"fleet-stat " + key + (status === key ? " chosen" : "")}
            onClick={() => setStatus(status === key ? "" : key)}
          >
            <span>{title}</span>
            <strong>{data?.counts[key] || 0}</strong>
          </button>
        ))}
      </div>
      <section className="fleet-system">
        <Activity size={20} />
        <div>
          <strong>Central monitoring server</strong>
          <small>
            Last health check: {when(data?.server.last_check)} ·{" "}
            {all.filter((d) => !d.retired).length} enrolled computers ·
            snapshots refresh every 4 seconds
          </small>
        </div>
        {data?.server.error ? (
          <Badge value="error" />
        ) : (
          <Badge value={data?.server.last_check ? "running" : "waiting"} />
        )}
      </section>
      <div className="filters">
        <label>
          Find a computer
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Name, asset tag, room, hostname or IP"
          />
        </label>
        <label>
          Connection
          <select value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="">All active enrollments</option>
            {["connected", "delayed", "disconnected", "waiting", "retired"].map(
              (s) => (
                <option key={s}>{s}</option>
              ),
            )}
          </select>
        </label>
        <label className="checkbox">
          <input
            type="checkbox"
            checked={issues}
            onChange={(e) => setIssues(e.target.checked)}
          />
          Needs attention only
        </label>
      </div>
      <section className="fleet-table-panel">
        <div className="section-top">
          <h2>
            <Monitor size={20} />
            Agent health
          </h2>
          <span className="muted">{rows.length} computers shown</span>
        </div>
        <div className="table-scroll">
          <table className="fleet-table">
            <thead>
              <tr>
                <th>Computer / location</th>
                <th>Connection</th>
                <th>Collection</th>
                <th>Last check-in</th>
                <th>Last log received</th>
                <th>Queued</th>
                <th>Investigate</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((d) => (
                <tr
                  key={d.id}
                  className={selected === d.id ? "selected-row" : ""}
                >
                  <td>
                    <button
                      className="machine-button"
                      onClick={() => setSelected(selected === d.id ? "" : d.id)}
                    >
                      <Machine machine={d} />
                    </button>
                    <small>
                      {d.metadata?.hostname || "Hostname pending"} · {d.os}
                    </small>
                    <small>
                      {addresses(d).slice(0, 2).join(" · ") ||
                        "IP addresses pending"}
                    </small>
                  </td>
                  <td>
                    <Badge value={d.connection} />
                    {d.connection === "delayed" && (
                      <small>Awaiting next heartbeat</small>
                    )}
                  </td>
                  <td>
                    <Badge value={d.collection} />
                    {Object.values(d.components || {}).some(
                      (r: any) =>
                        r.status === "error" || r.status === "limited",
                    ) && <small>Some sources need review</small>}
                  </td>
                  <td>
                    {d.last_seen_seconds === null
                      ? "Never"
                      : `${d.last_seen_seconds}s ago`}
                    <small>{when(d.last_seen)}</small>
                  </td>
                  <td>{when(d.last_event)}</td>
                  <td>{d.backlog}</td>
                  <td>
                    <div className="actions compact">
                      <button onClick={() => onLogs(d.id)}>
                        <ScrollText size={15} />
                        Logs
                      </button>
                      <button onClick={() => onNetwork(d.id)}>
                        <Wifi size={15} />
                        Connections
                      </button>
                      <button
                        aria-label={"Manage " + d.name}
                        onClick={() =>
                          setSelected(selected === d.id ? "" : d.id)
                        }
                      >
                        <Settings size={15} />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {!rows.length && (
          <Empty>
            No computers match. Enroll your lab computers in Devices, then
            configure each agent with its own credential.
          </Empty>
        )}
      </section>
      {device && (
        <section className="fleet-detail">
          <div className="section-top">
            <h2>
              <Machine machine={device} />
            </h2>
            <button onClick={() => setSelected("")}>Close details</button>
          </div>
          <div className="identity-columns">
            <div>
              <h3>Recognizable identity</h3>
              <form
                key={device.id}
                onSubmit={(e) => {
                  e.preventDefault();
                  const values = Object.fromEntries(
                    new FormData(e.currentTarget),
                  );
                  void act(
                    () => api("/devices/" + device.id, "PATCH", values),
                    "Computer identity saved. Existing evidence now links to this name.",
                  );
                }}
              >
                <label>
                  Display name
                  <input
                    name="name"
                    defaultValue={device.name}
                    required
                    maxLength={120}
                  />
                </label>
                <div className="inline-form">
                  <label>
                    Asset tag
                    <input
                      name="asset_tag"
                      defaultValue={device.asset_tag}
                      placeholder="LAB-PC-01"
                      maxLength={120}
                    />
                  </label>
                  <label>
                    Room / location
                    <input
                      name="location"
                      defaultValue={device.location}
                      placeholder="Cybersecurity lab · Desk 1"
                      maxLength={120}
                    />
                  </label>
                </div>
                <label>
                  Assigned person or team
                  <input
                    name="assigned_to"
                    defaultValue={device.assigned_to}
                    placeholder="Emily / Team A"
                    maxLength={120}
                  />
                </label>
                <button className="primary" disabled={Boolean(device.retired)}>
                  Save identity
                </button>
              </form>
              <p className="muted">
                The enrollment ID stays the same when a name or IP changes.
                Asset tags must be unique within your company's active devices.
              </p>
              <details>
                <summary>Technical identity & interfaces</summary>
                <p>
                  Enrollment ID: <code>{device.id}</code>
                </p>
                <p>
                  Hostname: {device.metadata?.hostname || "Not reported"}
                  <br />
                  Agent: {device.metadata?.agent_version || "Not reported"}
                  <br />
                  OS: {device.metadata?.os_release || device.os}
                  <br />
                  Server-observed peer: {device.peer_ip || "Not connected yet"}
                </p>
                <Json value={device.metadata?.interfaces || []} />
                <small>
                  MAC addresses identify adapters and may change. They are
                  supporting metadata, not the enrollment identity. Host details
                  are reported by the authenticated agent.
                </small>
              </details>
            </div>
            <div>
              <h3>Collector health</h3>
              {device.connection !== "connected" && (
                <p className="warning">
                  <AlertTriangle size={18} />
                  No fresh check-in. The last reported collector results may be
                  stale.
                </p>
              )}
              <div className="component-grid">
                {(device.os === "Windows"
                  ? ["windows", "protection", "network"]
                  : ["journal", "network"]
                ).map((name) => {
                  const r = device.components[name];
                  const disabled =
                    !device.enabled ||
                    device.config.maintenance ||
                    device.config[name] === false;
                  return (
                    <div key={name}>
                      <div className="section-top">
                        <strong>
                          {name === "windows"
                            ? "Windows event logs"
                            : name === "protection"
                              ? "Defender & firewall"
                              : name === "journal"
                                ? "Linux journal"
                                : "Network connections"}
                        </strong>
                        <Badge
                          value={
                            disabled
                              ? "disabled"
                              : device.connection !== "connected"
                                ? "unknown"
                                : r?.status || "waiting"
                          }
                        />
                      </div>
                      <small>
                        Last successful read: {when(r?.last_success)}
                      </small>
                      {r?.error && <p>{r.error}</p>}
                      <button
                        disabled={Boolean(device.retired)}
                        onClick={() =>
                          void act(() =>
                            api("/devices/" + device.id, "PATCH", {
                              [name]: device.config[name] === false,
                            }),
                          )
                        }
                      >
                        {device.config[name] === false ? "Enable" : "Disable"}{" "}
                        collector
                      </button>
                    </div>
                  );
                })}
              </div>
              {device.detail && <p className="error">{device.detail}</p>}
              <div className="actions">
                <button
                  disabled={Boolean(device.retired)}
                  onClick={() =>
                    void act(() =>
                      api("/devices/" + device.id, "PATCH", {
                        enabled: !device.enabled,
                      }),
                    )
                  }
                >
                  {device.enabled ? "Pause collection" : "Resume collection"}
                </button>
                <button
                  disabled={Boolean(device.retired)}
                  onClick={() =>
                    void act(() =>
                      api("/devices/" + device.id, "PATCH", {
                        maintenance: !device.config.maintenance,
                      }),
                    )
                  }
                >
                  {device.config.maintenance
                    ? "End maintenance"
                    : "Start maintenance"}
                </button>
              </div>
              <details>
                <summary>Replace an agent installation</summary>
                <p>
                  Use this after reinstalling the agent on this same computer.
                  It revokes the old credential and allows the next installation
                  to bind. Existing logs remain linked to this enrollment.
                </p>
                <button
                  disabled={Boolean(device.retired)}
                  onClick={() => {
                    if (
                      confirm(
                        "Revoke the existing agent credential and allow a replacement installation?",
                      )
                    )
                      void act(async () => {
                        const r = await api(
                          "/devices/" + device.id + "/replace-agent",
                          "POST",
                          {},
                        );
                        setCredential({ device: device.id, token: r.token });
                      }, "Old credential revoked. Configure the replacement agent.");
                  }}
                >
                  Replace agent credential
                </button>
                {credential?.device === device.id && (
                  <div className="credential">
                    <code>{credential?.token}</code>
                    <button onClick={() => setCredential(null)}>
                      Hide saved credential
                    </button>
                  </div>
                )}
              </details>
            </div>
          </div>
        </section>
      )}
      <details className="panel">
        <summary>Connection and health history — latest 100 changes</summary>
        {data?.history.map((h: Item) => (
          <div className="row" key={h.id}>
            <div>
              <strong>
                {h.name}
                {h.asset_tag ? " · " + h.asset_tag : ""}
              </strong>
              <small>
                {when(h.at)} · {h.location}
              </small>
              <p>{h.detail}</p>
            </div>
            <Badge value={h.state} />
          </div>
        ))}
      </details>
      <p className="muted">
        Check-ins run independently every 15 seconds. A delayed badge appears
        after 45 seconds; disconnected uses each device's contact deadline (90
        seconds by default). Quiet log sources and paused collection do not
        imply a network disconnect.
      </p>
    </>
  );
}

export function Connections({
  revision,
  initialDevice,
  act,
}: {
  revision: number;
  initialDevice: string;
  act: Action;
}) {
  const [device, setDevice] = useState(initialDevice),
    [protocol, setProtocol] = useState(""),
    [state, setState] = useState(""),
    [q, setQ] = useState(""),
    [offset, setOffset] = useState(0);
  const query = new URLSearchParams({
    device,
    protocol,
    state,
    q,
    offset: String(offset),
  });
  const { data, error } = useData("/network?" + query, revision);
  const { data: devices } = useData("/devices", revision);
  const change = (setter: (v: string) => void, v: string) => {
    setter(v);
    setOffset(0);
  };
  return (
    <>
      <p className="intro">
        See the TCP and UDP sockets each enrolled computer reports. Every
        connection is labeled with its source machine; nothing is inferred from
        a MAC address.
      </p>
      <DataError error={error} />
      <div className="warning">
        <Wifi size={21} />
        <span>
          {data?.note ||
            "Active socket snapshots, not packet capture. Short-lived connections can occur between observations."}
        </span>
      </div>
      <div className="filters">
        <label>
          Computer
          <select
            value={device}
            onChange={(e) => change(setDevice, e.target.value)}
          >
            <option value="">All enrolled computers</option>
            {devices?.map((d: Item) => (
              <option key={d.id} value={d.id}>
                {d.name} · {d.asset_tag || d.code}
              </option>
            ))}
          </select>
        </label>
        <label>
          Protocol
          <select
            value={protocol}
            onChange={(e) => change(setProtocol, e.target.value)}
          >
            <option value="">TCP & UDP</option>
            <option>TCP</option>
            <option>UDP</option>
          </select>
        </label>
        <label>
          Socket state
          <select
            value={state}
            onChange={(e) => change(setState, e.target.value)}
          >
            <option value="">All states</option>
            {[
              "ESTABLISHED",
              "LISTEN",
              "TIME_WAIT",
              "CLOSE_WAIT",
              "SYN_SENT",
              "BOUND",
            ].map((s) => (
              <option key={s}>{s}</option>
            ))}
          </select>
        </label>
        <label>
          Address, port or process
          <input
            value={q}
            onChange={(e) => change(setQ, e.target.value)}
            placeholder="192.168.10.12 or chrome.exe"
          />
        </label>
      </div>
      <div className="network-machines">
        {data?.devices.map((d: Item) => (
          <section key={d.machine.id}>
            <Machine machine={d.machine} />
            <div className="badges">
              <Badge value={d.connection} />
              <Badge value={d.stale ? "stale" : d.snapshot_status} />
            </div>
            <p>
              {d.total} observed sockets
              {d.truncated ? " · first 500 retained" : ""}
            </p>
            <small>
              Observed: {when(d.observed)}
              <br />
              Received: {when(d.received)}
            </small>
            {d.error && <p className="error">{d.error}</p>}
            <details>
              <summary>Interface byte counters</summary>
              <Json value={d.counters} />
              <small>
                Cumulative interface counters can reset after reboot. They are
                not traffic measurements for an individual connection.
              </small>
            </details>
          </section>
        ))}
      </div>
      <section className="fleet-table-panel">
        <div className="section-top">
          <h2>Reported connections</h2>
          <span>{data?.total || 0} matching · 100 per page</span>
        </div>
        <div className="table-scroll">
          <table className="fleet-table network-table">
            <thead>
              <tr>
                <th>Computer</th>
                <th>Protocol / state</th>
                <th>Local endpoint</th>
                <th>Remote endpoint</th>
                <th>Process</th>
                <th>Observation</th>
              </tr>
            </thead>
            <tbody>
              {data?.connections.map((c: Item, i: number) => (
                <tr key={c.machine.id + ":" + i}>
                  <td>
                    <Machine machine={c.machine} />
                  </td>
                  <td>
                    {c.protocol}
                    <small>{c.state}</small>
                  </td>
                  <td>
                    <code>
                      {c.local_ip}:{c.local_port}
                    </code>
                  </td>
                  <td>
                    <code>
                      {c.remote_ip
                        ? c.remote_ip + ":" + c.remote_port
                        : "No remote peer"}
                    </code>
                  </td>
                  <td>
                    {c.process || "Name unavailable"}
                    <small>PID {c.pid ?? "unavailable"}</small>
                  </td>
                  <td>
                    <Badge value={c.stale ? "stale" : "recent"} />
                    <small>{when(c.observed)}</small>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {data && !data.connections.length && (
          <Empty>
            No matching socket records. Check agent connection and the Network
            collector status on Agent health. An empty or stale snapshot does
            not prove there was no traffic.
          </Empty>
        )}
        <div className="actions">
          {offset > 0 && (
            <button onClick={() => setOffset(Math.max(0, offset - 100))}>
              Previous page
            </button>
          )}
          {data?.next != null && (
            <button onClick={() => setOffset(data.next)}>Next page</button>
          )}
        </div>
      </section>
    </>
  );
}
