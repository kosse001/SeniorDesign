"""Real Windows/Linux collection, independent heartbeats and active socket observations."""
import argparse
import getpass
import json
import os
import platform
import re
import sqlite3
import ssl
import subprocess
import sys
import time
import threading
import uuid
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime,timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))
from backend.protection_monitor import read_protection,protection_events
from agent.telemetry import identity,network_snapshot


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        raise ValueError('Redirect refused; use the exact Network Knight server URL')


def validate_url(url):
    p=urllib.parse.urlparse(url)
    if p.username or p.password or p.path not in ('','/') or p.query or p.fragment or not p.hostname:
        raise ValueError('Use a server origin, for example https://knight.example:8787')
    if p.scheme!='https' and not (p.scheme=='http' and p.hostname in ('127.0.0.1','localhost')):
        raise ValueError('Remote agents require HTTPS with a trusted certificate; HTTP is allowed only on loopback')
    return url.rstrip('/')


class Client:
    def __init__(self,config):
        self.url=validate_url(config['url']);self.token=config['token']
        self.installation=config.get('installation_id','')
        context=ssl.create_default_context(cafile=config.get('ca_file') or None)
        self.opener=urllib.request.build_opener(NoRedirect(),urllib.request.HTTPSHandler(context=context),urllib.request.ProxyHandler({}))

    def post(self,path,data):
        req=urllib.request.Request(self.url+path,data=json.dumps(data).encode(),headers={
            'Authorization':'Bearer '+self.token,'Content-Type':'application/json','X-Knight-Installation':self.installation},method='POST')
        with self.opener.open(req,timeout=10) as response:
            return json.load(response)


def linux_event(record):
    msg=record.get('MESSAGE','')
    if not isinstance(msg,str):msg=json.dumps(msg)
    action='system_event';severity='info';account='unknown';ip='unknown'
    failed=re.search(r'Failed (?:password|publickey) for (?:invalid user )?(\S+) from (\S+)',msg)
    success=re.search(r'Accepted (?:password|publickey) for (\S+) from (\S+)',msg)
    if failed or success:
        match=failed or success; account,ip=match.groups();action='login_failed' if failed else 'login_success';severity='medium' if failed else 'info'
    elif 'authentication failure' in msg.lower():
        action='login_failed';severity='medium'
        match=re.search(r'\buser=(\S+)',msg)
        if match:account=match.group(1)
        match=re.search(r'\brhost=(\S+)',msg)
        if match:ip=match.group(1)
    if account=='unknown' and record.get('_UID') is not None:
        try:
            import pwd
            account=pwd.getpwuid(int(record['_UID'])).pw_name
        except (ImportError,ValueError,KeyError): account='uid:'+str(record['_UID'])
    return dict(timestamp=datetime.fromtimestamp(int(record['__REALTIME_TIMESTAMP'])/1000000,timezone.utc).isoformat(),
                source='Linux:journal',action=action,severity=severity,host=record.get('_HOSTNAME',platform.node()),
                user=account,ip=ip,message=msg or '(empty journal message)',external_id='journal:'+record['__CURSOR'],
                details=dict(journal=record,identity_note='Account is parsed from authentication message, otherwise journal process UID; not necessarily the person responsible.'))


def read_journal(cursor):
    args=['journalctl','--output=json','--no-pager']
    args+=['--after-cursor',cursor,'--no-tail'] if cursor else ['-n','100']
    proc=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8',errors='replace')
    events=[];last=cursor
    try:
        for _ in range(200):
            line=proc.stdout.readline()
            if not line:break
            record=json.loads(line)
            events.append(linux_event(record));last=record['__CURSOR']
        if len(events)==200:proc.terminate()
        _,error=proc.communicate(timeout=5)
        if proc.returncode and len(events)<200:raise OSError(error[:500] or 'journalctl failed')
        return events,last,[error[:500]] if error.strip() else []
    finally:
        if proc.poll() is None:proc.kill();proc.wait()


class Agent:
    def __init__(self,config,directory):
        self.config=config;self.directory=Path(directory);self.directory.mkdir(parents=True,exist_ok=True)
        self.lock=threading.RLock()
        self.db=sqlite3.connect(self.directory/'outbox.sqlite',check_same_thread=False)
        self.db.executescript('PRAGMA journal_mode=WAL; CREATE TABLE IF NOT EXISTS pending(id INTEGER PRIMARY KEY,payload TEXT); CREATE TABLE IF NOT EXISTS state(key TEXT PRIMARY KEY,value TEXT);')
        iid=self.state('installation_id','') or str(uuid.uuid4())
        self.save([],{'installation_id':iid})
        self.config=dict(config,installation_id=iid)
        self.client=Client(self.config);self.heartbeat_client=Client(self.config);self.network_client=Client(self.config)
        self.checks={};self.error='';self.contact_error='';self.last_contact=None;self.revoked=threading.Event()
        self.components={};self.host={};self.policy=self.state('policy',dict(enabled=False,config=dict(windows=True,protection=True,journal=True,network=True,maintenance=False)))

    def state(self,key,default):
        with self.lock:row=self.db.execute('SELECT value FROM state WHERE key=?',(key,)).fetchone()
        return json.loads(row[0]) if row else default

    def queued(self):
        with self.lock:return self.db.execute('SELECT COUNT(*) FROM pending').fetchone()[0]

    def save(self,events,states):
        with self.lock,self.db:
            for event in events:
                payload=json.dumps(event)
                if len(payload.encode())>40000:
                    event['details']={'original_preview':payload[:24000],'truncated':True,'reason':'Source record exceeded 40 KB agent limit'}
                    event['message']=str(event.get('message',''))[:4000]
                    payload=json.dumps(event)
                self.db.execute('INSERT INTO pending(payload) VALUES(?)',(payload,))
            for key,value in states.items():self.db.execute('INSERT OR REPLACE INTO state VALUES(?,?)',(key,json.dumps(value)))

    def report(self,name,status,error=''):
        with self.lock:
            old=self.components.get(name,{})
            self.components[name]=dict(status=status,error=error[:1000],last_success=datetime.now(timezone.utc).isoformat() if status in ('ok','limited') else old.get('last_success'))

    def collect(self):
        if self.queued()>=100000:
            self.error='Outbox reached 100,000 records. Collection paused until uploads resume; source retention may cause gaps.';return
        cfg=self.policy['config'];problems=[]
        if not self.policy['enabled'] or cfg.get('maintenance'):
            for name in ('windows','protection','journal','network'):self.report(name,'disabled')
            return
        if os.name=='nt':
            if cfg.get('windows',True):
                path=self.directory/'windows-cursors.json';path.write_text(json.dumps(self.state('windows',{})),encoding='utf-8')
                try:
                    reply=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass','-File',str(ROOT/'agent/windows-poll.ps1'),'-CursorFile',str(path)],
                                         capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=25,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                    if reply.returncode:raise OSError(reply.stderr[:500])
                    data=json.loads(reply.stdout.lstrip('\ufeff'))
                    self.save(data['events'],{'windows':data['cursors']});problems.extend(data['problems'])
                    self.report('windows','error' if data['problems'] else 'ok',' | '.join(data['problems']))
                except (OSError,ValueError,subprocess.TimeoutExpired) as exc:
                    problems.append('Windows logs: '+str(exc)[:500]);self.report('windows','error',str(exc))
            else:self.report('windows','disabled')
            if cfg.get('protection',True):
                values,errors=read_protection();self.checks=values;problems.extend(errors)
                previous=self.state('protection',{})
                records=protection_events(previous,values)
                for event in records:
                    event['details']['observer_account']=event['user'];event['user']='unknown';event['ip']='unknown'
                    event['details']['identity_note']='Status observation does not identify who changed the setting or a remote IP.'
                self.save(records,{'protection':{**previous,**values}})
                self.report('protection','error' if errors else 'ok',' | '.join(errors))
            else:
                self.checks={};self.report('protection','disabled')
        elif platform.system()=='Linux' and cfg.get('journal',True):
            try:
                records,cursor,errors=read_journal(self.state('journal',''));self.save(records,{'journal':cursor});problems.extend(errors)
                self.report('journal','error' if errors else 'ok',' | '.join(errors))
            except (OSError,ValueError,subprocess.SubprocessError) as exc:
                problems.append('Linux journal: '+str(exc)[:500]);self.report('journal','error',str(exc))
        elif platform.system()=='Linux':self.report('journal','disabled')
        elif platform.system()!='Linux':problems.append('Unsupported platform: only Windows and Linux supported')
        self.error=' | '.join(problems)[:2000]

    def sample_network(self):
        if not self.policy['enabled'] or self.policy['config'].get('maintenance') or not self.policy['config'].get('network',True):
            self.report('network','disabled');return
        observation=network_snapshot()
        self.report('network',observation['status'],observation['error'])
        try:self.network_client.post('/api/agent/network',observation)
        except (OSError,ValueError) as exc:self.report('network','error','Snapshot upload failed: '+str(exc))

    def network_loop(self,stop):
        while not stop.is_set() and not self.revoked.is_set():
            try:self.sample_network()
            except (OSError,ValueError) as exc:self.report('network','error',str(exc))
            stop.wait(15)

    def flush(self):
        for _ in range(5):
            with self.lock:rows=self.db.execute('SELECT id,payload FROM pending ORDER BY id LIMIT 100').fetchall()
            batch=[];size=20
            for row in rows:
                encoded=len(row[1].encode())+2
                if size+encoded>850000:break
                batch.append(row);size+=encoded
            if not batch:return
            result=self.client.post('/api/agent/events',{'events':[json.loads(r[1]) for r in batch]})
            if result.get('accepted',0)+result.get('duplicates',0)!=len(batch):raise ValueError('Server did not acknowledge the complete batch')
            with self.lock,self.db:self.db.executemany('DELETE FROM pending WHERE id=?',[(r[0],) for r in batch])

    def pulse(self):
        try:self.host=identity()
        except (OSError,ValueError):pass
        with self.lock:
            network_error=self.components.get('network',{})
            detail=' | '.join(filter(None,[self.error,network_error.get('error','') if network_error.get('status') in ('error','limited') else '']))[:2000]
            payload=dict(backlog=self.queued(),checks=dict(self.checks),error=detail,metadata=dict(self.host),components=dict(self.components))
        self.policy=self.heartbeat_client.post('/api/agent/heartbeat',payload)
        self.save([],{'policy':self.policy})
        self.last_contact=datetime.now(timezone.utc).isoformat();self.contact_error=''

    def heartbeat_loop(self,stop):
        while not stop.is_set():
            try:self.pulse()
            except (OSError,ValueError) as exc:
                self.contact_error=str(exc)[:1000]
                if isinstance(exc,urllib.error.HTTPError) and exc.code in (401,409):self.revoked.set();return
            stop.wait(15)

    def step(self,heartbeat=True,network=True):
        if heartbeat:self.pulse()
        self.collect()
        if network:self.sample_network()
        if self.policy['enabled'] and not self.policy['config'].get('maintenance'):self.flush()
        if heartbeat:self.pulse()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config',default=str(ROOT/'agent-data/config.json'))
    parser.add_argument('--configure',action='store_true');parser.add_argument('--once',action='store_true')
    args=parser.parse_args();path=Path(args.config).resolve()
    if args.configure:
        url=validate_url(input('Server URL (https://your-server:8787): ').strip())
        token=getpass.getpass('Device credential (from the admin dashboard): ').strip()
        ca=input('Trusted CA PEM file, or Enter for system trust: ').strip()
        previous=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
        if not token:parser.error('A device credential is required')
        previous.update(url=url,token=token,ca_file=ca)
        path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(previous),encoding='utf-8')
        try:os.chmod(path,0o600)
        except OSError:pass
        print('Agent configured. Keep this credential file private.')
    if not path.exists():parser.error('Configure this agent first with --configure')
    lockfile=(path.parent/'agent.lock').open('a+b');lockfile.write(b'0');lockfile.flush();lockfile.seek(0)
    try:
        if os.name=='nt':
            import msvcrt
            msvcrt.locking(lockfile.fileno(),msvcrt.LK_NBLCK,1)
        else:
            import fcntl
            fcntl.flock(lockfile,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except OSError:parser.error('This agent is already running')
    agent=Agent(json.loads(path.read_text(encoding='utf-8')),path.parent)
    stop=threading.Event()
    thread=threading.Thread(target=agent.heartbeat_loop,args=(stop,),daemon=True)
    network_thread=threading.Thread(target=agent.network_loop,args=(stop,),daemon=True)
    if not args.once:thread.start();network_thread.start()
    print('Network Knight agent started. Real OS logs only. Ctrl+C stops collection.',flush=True)
    try:
        while True:
            if agent.revoked.is_set():
                print('Credential invalid, revoked or copied from another installation. Enroll this computer with its own credential.',flush=True);break
            started=time.monotonic()
            try:
                agent.step(heartbeat=args.once,network=args.once)
                print('Contact:',agent.last_contact or 'waiting','| queued:',agent.queued(),'|',agent.contact_error or agent.error or 'collection healthy',flush=True)
            except (OSError,ValueError) as exc:
                if isinstance(exc,urllib.error.HTTPError) and exc.code==401:
                    print('Device credential revoked or invalid. Collection stopped; update the agent configuration.',flush=True)
                    break
                agent.collect()
                agent.error=('Upload/contact unavailable: '+str(exc)+' | '+agent.error)[:2000]
                print('Connection/ingestion unavailable; queued:',agent.queued(),'|',str(exc)[:300],flush=True)
            if args.once:break
            time.sleep(max(1,10-(time.monotonic()-started)))
    except KeyboardInterrupt:print('Agent stopped. Queued events retained.')
    finally:
        stop.set()
        if thread.is_alive():thread.join(timeout=15)
        if network_thread.is_alive():network_thread.join(timeout=15)
        agent.db.close();lockfile.close()


if __name__=='__main__':main()
