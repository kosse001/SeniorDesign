"""Explainable event rules. Runs inside the caller's SQLite transaction."""
import json
import re
from datetime import datetime, timedelta, timezone


def rule(id, name, logic, severity, input):
    return dict(id=id, name=name, logic=logic, severity=severity, input=input)


RULES = [
    rule('WIN-012', 'Workstation locked', 'Security event 4800: workstation locked', 'info', 'Windows collector: Security'),
    rule('AUTH-001', 'Failed login burst', '5 failed logins in 60 seconds, same source, host, IP and user', 'high', 'Windows 4625 or normalized login_failed'),
    rule('WIN-001', 'Windows audit log cleared', 'Security event 1102', 'critical', 'Windows collector: Security'),
    rule('WIN-002', 'Windows account created', 'Security event 4720; verify authorization', 'medium', 'Windows collector: Security'),
    rule('WIN-003', 'Windows service installed', 'System 7045 / Security 4697; verify authorization', 'medium', 'Windows collector: System / Security'),
    rule('WIN-004', 'Defender threat detected', 'Defender event 1116', 'high', 'Windows collector: Defender Operational'),
    rule('AUTH-002', 'Successful login after failures', 'A successful login following 5 failures in 5 minutes for the same source, host, IP and user', 'high', 'Windows 4625 + 4624, or normalized login_failed + login_success'),
    rule('AUTH-003', 'Possible password spraying', '10 failed logins across at least 5 known usernames in 5 minutes from the same known IP, source and host', 'high', 'Windows 4625 or normalized login_failed; requires usable IP and usernames'),
    rule('WIN-005', 'Windows account locked out', 'Security event 4740; investigate repeated authentication failures', 'medium', 'Windows collector: Security'),
    rule('WIN-006', 'Windows account deleted', 'Security event 4726; verify authorization', 'medium', 'Windows collector: Security'),
    rule('WIN-007', 'Administrative group member added', 'Group member addition to local Administrators, Domain Admins or Enterprise Admins, identified by group SID', 'high', 'Windows 4732 / 4728 / 4756, with details.fields.TargetSid'),
    rule('WIN-008', 'Windows audit policy changed', 'Security event 4719; review the recorded audit policy change', 'high', 'Windows collector: Security; policy changes may be legitimate'),
    rule('WIN-009', 'Windows scheduled task created', 'Security event 4698; review the recorded task and author', 'medium', 'Windows collector: Security; task creation is not proof of persistence abuse'),
    rule('WIN-010', 'Defender real-time protection disabled', 'Defender Operational event 5001, or antivirus/real-time protection observed OFF', 'high', 'Windows Event collector or V1 read-only Defender status monitor; other antivirus products not assessed'),
    rule('WIN-011', 'Windows Firewall profile disabled', 'A Windows Firewall profile is observed disabled, initially or after a change', 'high', 'V1 protection monitor: read-only Get-NetFirewallProfile'),
    rule('ML-001', 'Anomalous event pattern (Isolation Forest)', 'Unsupervised Isolation Forest outlier score below threshold across event rate, port, severity, and auth features', 'medium', 'Normalized collector event stream (requires 50+ baseline events per company)'),
    rule('NET-001', 'Unencrypted HTTP website connection', 'Browser established an unencrypted TCP connection on port 80 to a non-local address', 'medium', 'Agent network socket observations (TCP port 80)'),
    rule('NET-002', 'Repeated unencrypted HTTP activity', '3 or more unencrypted HTTP (port 80) connections from the same device within 5 minutes', 'high', 'Normalized unprotected_http_site events'),
    rule('NET-003', 'Unexpected outbound connection on high-risk port', 'Connection or event involving port 4444, 1337, 5900, 23, or 6667', 'high', 'Normalized events or network telemetry with high-risk destination/local port'),
    rule('WIN-013', 'Malware detection burst', '3 or more malware_detected events on the same device within 5 minutes', 'critical', 'Normalized malware_detected events'),
    rule('WIN-014', 'Service installation burst', '3 or more service_installed events on the same device within 5 minutes', 'high', 'Normalized service_installed events'),
    rule('TLS-001', 'SSL/TLS certificate warning', 'Browser, proxy, or collector reported an invalid, expired, or untrusted TLS/SSL certificate', 'medium', 'Normalized tls_cert_warning or ssl_warning events'),
]

BY_ID = {r['id']: r for r in RULES}
SINGLE = {'workstation_locked': 'WIN-012', 'audit_cleared': 'WIN-001', 'account_created': 'WIN-002',
          'service_installed': 'WIN-003', 'malware_detected': 'WIN-004',
          'account_locked': 'WIN-005', 'account_deleted': 'WIN-006',
          'audit_policy_changed': 'WIN-008', 'scheduled_task_created': 'WIN-009',
          'defender_disabled': 'WIN-010', 'firewall_disabled': 'WIN-011'}


def known(value):
    return str(value).strip().lower() not in ('', '-', 'unknown', 'none', 'null')


def detect(db, e, enabled=None, versions=None, anomaly_detector=None):
    def window(action, seconds, account=False):
        fields = ['dataset', 'source', 'host', 'ip'] + (['user'] if account else [])
        start = (datetime.fromisoformat(e['ts']) - timedelta(seconds=seconds)).isoformat(timespec='milliseconds')
        where = ' AND '.join(f'{f}=?' for f in fields)
        rows = db.execute(f'SELECT * FROM events WHERE {where} AND action=? AND ts BETWEEN ? AND ? ORDER BY ts,id',
                          [e[f] for f in fields] + [action, start, e['ts']]).fetchall()
        return rows, json.dumps([e[f] for f in fields])

    def emit(rule_id, rows, group, merge=True):
        if enabled is not None and rule_id not in enabled:
            return
        if versions:
            group += '|v' + str(versions[rule_id])
        ids = [str(r['id']) for r in rows]
        current = datetime.now(timezone.utc)
        stamp = current.isoformat(timespec='milliseconds')
        if merge:
            old = db.execute('SELECT * FROM alerts WHERE ruleId=? AND group_key=? AND dataset=? AND updatedAt>=? ORDER BY id DESC LIMIT 1',
                             (rule_id, group, e['dataset'], (current-timedelta(seconds=60)).isoformat(timespec='milliseconds'))).fetchone()
            if old:
                ids = list(dict.fromkeys(json.loads(old['eventIds']) + ids))
                db.execute('UPDATE alerts SET eventIds=?,updatedAt=? WHERE id=?', (json.dumps(ids), stamp, old['id']))
                return
        r = BY_ID[rule_id]
        db.execute("INSERT INTO alerts(ruleId,title,severity,status,createdAt,updatedAt,group_key,dataset,eventIds) VALUES(?,?,?,'open',?,?,?,?,?)",
                   (rule_id, r['name'], r['severity'], stamp, stamp, group, e['dataset'], json.dumps(ids)))

    action = e['action']
    if action == 'login_failed':
        rows, group = window(action, 60, account=True)
        if len(rows) >= 5:
            emit('AUTH-001', rows, group)
    if action == 'login_failed' and known(e['ip']):
        rows, group = window(action, 300)
        rows = [r for r in rows if known(r['user'])]
        if len(rows) >= 10 and len({r['user'].casefold() for r in rows}) >= 5:
            emit('AUTH-003', rows, group)
    if action == 'login_success' and known(e['user']):
        rows, group = window('login_failed', 300, account=True)
        # The success must follow the failures, including timestamp ties only
        # when failure records were received before this success.
        if len(rows) >= 5:
            emit('AUTH-002', [*rows, e], group)
    if action in SINGLE:
        emit(SINGLE[action], [e], str(e['id']), merge=False)
    if action == 'group_member_added':
        details = e['details']
        fields = details.get('fields', {})
        sid = str(fields.get('TargetSid', '')) if isinstance(fields, dict) else ''
        if sid == 'S-1-5-32-544' or re.fullmatch(r'S-1-5-21-\d+-\d+-\d+-(512|519)', sid):
            emit('WIN-007', [e], str(e['id']), merge=False)
    def window_device(action, seconds):
        start = (datetime.fromisoformat(e['ts']) - timedelta(seconds=seconds)).isoformat(timespec='milliseconds')
        rows = db.execute(
            'SELECT * FROM events WHERE dataset=? AND host=? AND action=? AND ts BETWEEN ? AND ? ORDER BY ts,id',
            (e['dataset'], e['host'], action, start, e['ts']),
        ).fetchall()
        return rows, json.dumps([e['dataset'], e['host'], action])

    if action == 'unprotected_http_site':
        group = json.dumps([e['dataset'], e['ip'], str(e['details'].get('process', ''))])
        emit('NET-001', [e], group)
        burst_rows, burst_group = window_device('unprotected_http_site', 300)
        if len(burst_rows) >= 3:
            emit('NET-002', burst_rows, burst_group)
    if action in ('tls_cert_warning', 'ssl_warning'):
        domain = str(e.get('details', {}).get('domain') or e.get('ip') or 'unknown') if isinstance(e.get('details'), dict) else str(e.get('ip') or 'unknown')
        emit('TLS-001', [e], json.dumps([e['dataset'], domain, action]))
    if action == 'malware_detected':
        burst_rows, burst_group = window_device('malware_detected', 300)
        if len(burst_rows) >= 3:
            emit('WIN-013', burst_rows, burst_group)
    if action == 'service_installed':
        burst_rows, burst_group = window_device('service_installed', 300)
        if len(burst_rows) >= 3:
            emit('WIN-014', burst_rows, burst_group)
    raw_port = e.get('port')
    if raw_port not in (None, ''):
        try:
            port_num = int(raw_port)
        except (ValueError, TypeError):
            port_num = -1
        if port_num in (4444, 1337, 5900, 23, 6667):
            emit('NET-003', [e], json.dumps([e['dataset'], e['ip'], port_num]))

    if anomaly_detector is not None and (enabled is None or 'ML-001' in enabled):
        result = anomaly_detector.score_event(db, e)
        if result and result['is_anomaly']:
            group = json.dumps([e['dataset'], e['source'], e['host'], e['action']])
            emit('ML-001', [e], group)
            db.execute(
                "UPDATE alerts SET score=?, model_version='isolation-forest-v1' WHERE id=(SELECT MAX(id) FROM alerts WHERE ruleId='ML-001' AND dataset=?)",
                (result['score'], e['dataset']),
            )
