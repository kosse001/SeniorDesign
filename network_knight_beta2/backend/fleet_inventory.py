"""Agent contact, human-readable identity and bounded network observations."""
import ipaddress

import json

from datetime import datetime, timezone

from fastapi import HTTPException, Request

from backend.fleet_core import stamp, decode

from backend.normalization import normalize

BROWSERS = {
    'chrome.exe', 'msedge.exe', 'firefox.exe', 'brave.exe', 'opera.exe',
    'vivaldi.exe', 'iexplore.exe', 'chrome', 'chromium', 'firefox', 'msedge',
}
LOCAL_IPS = {'', '127.0.0.1', '::1', '0.0.0.0', '::'}


def migrate(db):
    columns={r[1] for r in db.execute('PRAGMA table_info(devices)')}
    for name,definition in {
        'asset_tag':"TEXT NOT NULL DEFAULT ''",'location':"TEXT NOT NULL DEFAULT ''",
        'assigned_to':"TEXT NOT NULL DEFAULT ''",'metadata':"TEXT NOT NULL DEFAULT '{}'",
        'components':"TEXT NOT NULL DEFAULT '{}'",'installation_id':"TEXT NOT NULL DEFAULT ''",
        'peer_ip':"TEXT NOT NULL DEFAULT ''"
    }.items():
        if name not in columns:db.execute(f'ALTER TABLE devices ADD COLUMN {name} {definition}')
    db.executescript('''
      CREATE UNIQUE INDEX IF NOT EXISTS device_asset ON devices(tenant,asset_tag) WHERE asset_tag!='' AND retired=0;
      CREATE TABLE IF NOT EXISTS device_network(device TEXT PRIMARY KEY,tenant TEXT,received TEXT,observed TEXT,status TEXT,error TEXT,total INTEGER,truncated INTEGER,connections TEXT,counters TEXT);
      CREATE TABLE IF NOT EXISTS network_samples(id INTEGER PRIMARY KEY,tenant TEXT,device TEXT,received TEXT,total INTEGER,status TEXT);
      CREATE INDEX IF NOT EXISTS network_sample_scope ON network_samples(tenant,device,received);
    ''')
    db.commit()


def label(d):
    return {'id':d['id'],'name':d['name'],'code':'NK-'+d['id'][:8].upper(),
            'asset_tag':d['asset_tag'],'location':d['location'],'assigned_to':d['assigned_to']}


def display_device(row, current=None):
    d=decode(row);d.pop('credential',None);d.pop('installation_id',None)
    d['metadata']=json.loads(d['metadata']);d['components']=json.loads(d['components'])
    current=current or datetime.now(timezone.utc)
    age=max(0,(current-datetime.fromisoformat(d['last_seen'])).total_seconds()) if d['last_seen'] else None
    deadline=d['config']['offline_seconds']
    d['connection']='retired' if d['retired'] else 'waiting' if age is None else 'disconnected' if age>=deadline else 'delayed' if age>=min(45,deadline/2) else 'connected'
    d['last_seen_seconds']=round(age) if age is not None else None
    d['code']='NK-'+d['id'][:8].upper()
    d['collection']='paused' if not d['enabled'] or d['config']['maintenance'] else d['health']
    return d


def string(value,maximum):
    if not isinstance(value,str) or len(value)>maximum:raise ValueError('Invalid telemetry text')
    return value


def ip(value):
    value=string(value,100)
    if value:ipaddress.ip_address(value.split('%')[0])
    return value


def metadata(value):
    if not isinstance(value,dict):raise ValueError('metadata must be an object')
    result={k:string(value.get(k,''),160) for k in ('hostname','os_release','agent_version')}
    interfaces=value.get('interfaces',[])
    if not isinstance(interfaces,list) or len(interfaces)>32:raise ValueError('Maximum 32 interfaces')
    result['interfaces']=[]
    for item in interfaces:
        if not isinstance(item,dict) or not isinstance(item.get('ips'),list) or len(item['ips'])>16 or type(item.get('up')) is not bool:raise ValueError('Invalid interface')
        result['interfaces'].append(dict(name=string(item.get('name',''),120),mac=string(item.get('mac',''),64),up=item['up'],ips=[ip(a) for a in item['ips']]))
    return result


def components(value):
    if not isinstance(value,dict) or any(k not in ('windows','protection','journal','network') for k in value):raise ValueError('Invalid collector names')
    result={}
    for name,v in value.items():
        if not isinstance(v,dict) or v.get('status') not in ('ok','error','disabled','waiting','limited'):raise ValueError('Invalid collector status')
        last=v.get('last_success')
        if last is not None:
            parsed=datetime.fromisoformat(last)
            if parsed.tzinfo is None:raise ValueError('Collector timestamp needs timezone')
            last=stamp(parsed.astimezone(timezone.utc))
        result[name]=dict(status=v['status'],error=string(v.get('error',''),1000),last_success=last)
    return result


def installation(req,d):
    supplied=req.headers.get('x-knight-installation','')
    if d['installation_id'] and supplied!=d['installation_id']:
        raise HTTPException(409,'This credential belongs to another agent installation. Do not copy agent-data; enroll each computer separately.')
    return supplied


def record_heartbeat(engine,d,req,data):
    """Called under the engine transaction; a credential binds to its first installation."""
    meta=metadata(data['metadata']) if 'metadata' in data else None
    reports=components(data['components']) if 'components' in data else None
    iid=installation(req,d)
    if iid and (len(iid)!=36 or any(c not in '0123456789abcdef-' for c in iid)):
        raise ValueError('Invalid installation ID')
    if iid and not d['installation_id']:
        engine.db.execute('UPDATE devices SET installation_id=? WHERE id=?',(iid,d['id']))
        engine.audit(d['tenant'],'agent','installation_bound',{'device':d['id']})
    if meta is not None:engine.db.execute('UPDATE devices SET metadata=? WHERE id=?',(json.dumps(meta),d['id']))
    if reports is not None:engine.db.execute('UPDATE devices SET components=? WHERE id=?',(json.dumps(reports),d['id']))
    engine.db.execute('UPDATE devices SET peer_ip=? WHERE id=?',(req.client.host if req.client else '',d['id']))


def enrich(engine,tenant,items):
    devices={r['id']:label(r) for r in engine.db.execute('SELECT * FROM devices WHERE tenant=?',(tenant,))}
    for item in items:item['machine']=devices.get(item.get('device'))
    return items


def valid_snapshot(data):
    if data.get('status') not in ('ok','limited','error','disabled'):raise ValueError('Invalid network status')
    observed=datetime.fromisoformat(data.get('observed',''))
    if observed.tzinfo is None or (observed-datetime.now(timezone.utc)).total_seconds()>300:raise ValueError('Invalid observation time')
    rows=data.get('connections')
    if not isinstance(rows,list) or len(rows)>500:raise ValueError('Maximum 500 connections per snapshot')
    clean=[]
    for row in rows:
        if not isinstance(row,dict) or row.get('protocol') not in ('TCP','UDP'):raise ValueError('Invalid connection')
        for field in ('local_port','remote_port'):
            if type(row.get(field)) is not int or not 0<=row[field]<=65535:raise ValueError('Invalid port')
        pid=row.get('pid')
        if pid is not None and (type(pid) is not int or pid<0):raise ValueError('Invalid process ID')
        clean.append(dict(protocol=row['protocol'],local_ip=ip(row.get('local_ip','')),remote_ip=ip(row.get('remote_ip','')),
                          local_port=row['local_port'],remote_port=row['remote_port'],pid=pid,
                          process=string(row.get('process',''),160),state=string(row.get('state',''),40)))
    total=data.get('total');truncated=data.get('truncated')
    if type(total) is not int or total<len(clean) or total>10000000 or type(truncated) is not bool or truncated!=(total>len(clean)):raise ValueError('Inconsistent network totals')
    counters=data.get('counters',{})
    if not isinstance(counters,dict) or len(counters)>32:raise ValueError('Invalid interface counters')
    for name,values in counters.items():
        string(name,120)
        if not isinstance(values,dict) or set(values)!={'bytes_sent','bytes_received'} or any(type(v) is not int or v<0 for v in values.values()):raise ValueError('Invalid byte counters')
    return dict(observed=stamp(observed.astimezone(timezone.utc)),status=data['status'],error=string(data.get('error',''),1000),
                total=total,truncated=truncated,connections=clean,counters=counters)


def install(api,engine,user,agent,body,owned):
    db,lock=engine.db,engine.lock

    @api.get('/api/fleet-health')
    def fleet_health(req:Request):
        u=user(req,'admin')
        with lock:
            devices=[display_device(r) for r in db.execute('SELECT * FROM devices WHERE tenant=? ORDER BY retired,name,id',(u['tenant'],))]
            counts={k:sum(d['connection']==k for d in devices) for k in ('connected','delayed','disconnected','waiting','retired')}
            return dict(devices=devices,counts=counts,now=stamp(),server=dict(last_check=api.state.worker_last,error=api.state.worker_error),
                        history=[dict(r) for r in db.execute('SELECT h.*,d.name,d.asset_tag,d.location FROM health_history h JOIN devices d ON d.id=h.device AND d.tenant=h.tenant WHERE h.tenant=? ORDER BY h.id DESC LIMIT 100',(u['tenant'],))])

    @api.post('/api/devices/{did}/replace-agent')
    def replace(did:str,req:Request):
        import secrets
        from backend.fleet_core import digest
        u=user(req,'admin');token=secrets.token_urlsafe(32)
        with lock,db:
            d=owned('devices',did,u['tenant'])
            if d['retired']:raise HTTPException(409,'Enroll a new device for a retired computer')
            db.execute("UPDATE devices SET credential=?,installation_id='',last_seen=NULL,metadata='{}',components='{}',checks='{}',peer_ip='',health='waiting',detail='',backlog=0,enrolled=? WHERE id=?",(digest(token),stamp(),did))
            db.execute('DELETE FROM device_network WHERE device=?',(did,))
            engine.audit(u['tenant'],u['username'],'agent_replaced',{'device':did})
        return dict(token=token,device=did)

    @api.post('/api/agent/network')
    async def snapshot(req:Request):
        d=agent(req);installation(req,d)
        cfg=json.loads(d['config'])
        if not d['enabled'] or cfg['maintenance'] or not cfg.get('network',True):raise HTTPException(409,'Network observation paused')
        try:data=valid_snapshot(await body(req))
        except (ValueError,TypeError,KeyError) as exc:raise HTTPException(400,str(exc))
        with lock,db:
            previous=db.execute('SELECT observed FROM device_network WHERE device=?',(d['id'],)).fetchone()
            if previous and previous[0]>data['observed']:return dict(accepted=False,reason='Older snapshot ignored')
            db.execute('INSERT OR REPLACE INTO device_network VALUES(?,?,?,?,?,?,?,?,?,?)',(d['id'],d['tenant'],stamp(),data['observed'],data['status'],data['error'],data['total'],int(data['truncated']),json.dumps(data['connections']),json.dumps(data['counters'])))
            db.execute('INSERT INTO network_samples(tenant,device,received,total,status) VALUES(?,?,?,?,?)',(d['tenant'],d['id'],stamp(),data['total'],data['status']))
            db.execute("DELETE FROM network_samples WHERE received < strftime('%Y-%m-%dT%H:%M:%f+00:00','now','-1 day')")
        http_events = []
        for c in data['connections']:
            proc = c.get('process', '').lower()
            if (
                c.get('protocol') == 'TCP'
                and c.get('state') == 'ESTABLISHED'
                and c.get('remote_port') == 80
                and c.get('remote_ip', '') not in LOCAL_IPS
                and proc in BROWSERS
            ):
                http_events.append(normalize({
                    'timestamp': data['observed'],
                    'source': 'agent:network',
                    'action': 'unprotected_http_site',
                    'severity': 'medium',
                    'host': d['name'],
                    'ip': c['remote_ip'],
                    'user': 'unknown',
                    'port': 80,
                    'message': f"Browser {c['process']} opened an unencrypted HTTP (port 80) connection to {c['remote_ip']}",
                    'external_id': f"net-http:{c['remote_ip']}:{proc}:{data['observed'][:16]}",
                    'details': c,
                }))
        risky_ports = {4444, 1337, 5900, 23, 6667}
        for c in data['connections']:
            rport = c.get('remote_port')
            lport = c.get('local_port')
            rip = c.get('remote_ip', '')
            proc = c.get('process', '')
            if c.get('protocol') == 'TCP' and c.get('state') in ('ESTABLISHED', 'LISTEN'):
                hit_port = rport if rport in risky_ports and rip not in LOCAL_IPS else (lport if lport in risky_ports and c.get('state') == 'LISTEN' else None)
                if hit_port is not None:
                    http_events.append(normalize({
                        'timestamp': data['observed'],
                        'source': 'agent:network',
                        'action': 'risky_port_connection',
                        'severity': 'high',
                        'host': d['name'],
                        'ip': rip if rip not in LOCAL_IPS else '127.0.0.1',
                        'user': 'unknown',
                        'port': hit_port,
                        'message': f"Process {proc or 'unknown'} activity on high-risk TCP port {hit_port} ({rip or 'local'}:{hit_port})",
                        'external_id': f"net-risk:{hit_port}:{rip}:{proc}:{data['observed'][:16]}",
                        'details': c,
                    }))
        if http_events:
            engine.ingest(d, http_events)
        return dict(accepted=True)




    @api.get('/api/network')
    def network(req:Request,device:str='',offset:int=0):
        u=user(req,'admin');offset=max(0,offset)
        with lock:
            machines=[display_device(r) for r in db.execute('SELECT * FROM devices WHERE tenant=? AND (?=\'\' OR id=?) ORDER BY name',(u['tenant'],device,device))]
            if device and not machines:raise HTTPException(404,'Device not found')
            records=[];summaries=[]
            for d in machines:
                row=db.execute('SELECT * FROM device_network WHERE tenant=? AND device=?',(u['tenant'],d['id'])).fetchone()
                paused=not d['enabled'] or d['retired'] or d['config'].get('maintenance') or not d['config'].get('network',True)
                summary=dict(machine=label(d),connection=d['connection'],snapshot_status='disabled' if paused else 'waiting',received=None,observed=None,stale=True,total=0,truncated=False,counters={},error='')
                if row:
                    age=max((datetime.now(timezone.utc)-datetime.fromisoformat(row[field])).total_seconds() for field in ('received','observed'))
                    summary.update(snapshot_status='disabled' if paused else row['status'],received=row['received'],observed=row['observed'],
                                   stale=paused or age>45 or d['connection']!='connected',total=row['total'],truncated=bool(row['truncated']),counters=json.loads(row['counters']),error=row['error'])
                    for c in json.loads(row['connections']):
                        if req.query_params.get('protocol') and c['protocol']!=req.query_params['protocol']:continue
                        if req.query_params.get('state') and c['state']!=req.query_params['state']:continue
                        q=req.query_params.get('q','').casefold()[:200]
                        if q and q not in ' '.join(str(v) for v in c.values()).casefold():continue
                        records.append(dict(c,machine=label(d),stale=summary['stale'],observed=row['observed']))
                summaries.append(summary)
            return dict(devices=summaries,connections=records[offset:offset+100],total=len(records),next=offset+100 if len(records)>offset+100 else None,
                        note='Sampled TCP/UDP socket observations from enrolled agents. Short-lived connections may be missed. This is not packet capture or complete network traffic history. Counters are per-interface cumulative byte counts, not per-connection traffic.')
