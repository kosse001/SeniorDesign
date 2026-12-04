"""Fabricated fixtures live only in temporary test databases, never the dashboard."""
import json
import tempfile
import threading
import unittest
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.fleet import create_app
from backend.fleet_core import Engine, stamp
from backend.fleet_inventory import display_device, valid_snapshot
from agent.knight_agent import Agent

H={'X-Network-Knight':'dashboard'}
PASSWORD='isolated-fleet-test-password'


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.app=create_app(self.temp.name,worker=False)
        self.e=self.app.state.engine;self.db=self.e.db;self.c=TestClient(self.app)
        self.tenant=self.e.create_company('Test lab','admin',PASSWORD,True)
        self.other=self.e.create_company('Separate lab','other',PASSWORD)
        self.did,self.key=self.e.enroll(self.tenant,'Desk one','Windows')
        self.did2,self.key2=self.e.enroll(self.other,'Desk one','Windows')
        self.login('admin')

    def tearDown(self):self.c.close();self.e.close();self.temp.cleanup()
    def login(self,name):self.assertEqual(self.c.post('/api/login',headers=H,json=dict(username=name,password=PASSWORD)).status_code,200)
    def headers(self,key=None,iid=None):return {'Authorization':'Bearer '+(key or self.key),**({'X-Knight-Installation':iid} if iid else {})}
    def heartbeat(self,key=None,iid=None,**extra):return self.c.post('/api/agent/heartbeat',headers=self.headers(key,iid),json=dict(backlog=0,checks={},error='',**extra))
    def snapshot(self,n=1):return dict(observed=stamp(),status='ok',error='',total=n,truncated=False,counters={},connections=[dict(protocol='TCP',local_ip='192.0.2.1',local_port=1000+i,remote_ip='192.0.2.2',remote_port=443,pid=42,process='test-only.exe',state='ESTABLISHED') for i in range(n)])
    def network(self,data,key=None,iid=None):return self.c.post('/api/agent/network',headers=self.headers(key,iid),json=data)

    def test_contact_states_are_independent_of_collection(self):
        current=datetime.now(timezone.utc)
        for seconds,expected in [(None,'waiting'),(0,'connected'),(44,'connected'),(45,'delayed'),(89,'delayed'),(90,'disconnected')]:
            with self.db:self.db.execute('UPDATE devices SET last_seen=?,enabled=0 WHERE id=?',(stamp(current-timedelta(seconds=seconds)) if seconds is not None else None,self.did))
            d=display_device(self.db.execute('SELECT * FROM devices WHERE id=?',(self.did,)).fetchone(),current)
            self.assertEqual(d['connection'],expected);self.assertEqual(d['collection'],'paused')
        with self.db:self.db.execute('UPDATE devices SET retired=1 WHERE id=?',(self.did,))
        self.assertEqual(self.c.get('/api/fleet-health').json()['devices'][0]['connection'],'retired')

    def test_inventory_permissions_and_company_isolation(self):
        self.assertEqual(len(self.c.get('/api/fleet-health').json()['devices']),1)
        self.assertEqual(self.c.get('/api/network?device='+self.did2).status_code,404)
        for role in ['viewer','analyst']:
            self.c.post('/api/users',headers=H,json=dict(username=role,password=PASSWORD,role=role));self.login(role)
            for path in ['/api/fleet-health','/api/network']:self.assertEqual(self.c.get(path).status_code,403)
            self.assertEqual(self.c.post('/api/devices/'+self.did+'/replace-agent',headers=H,json={}).status_code,403)
            self.login('admin')

    def test_names_assets_and_evidence_use_authenticated_device(self):
        event=dict(timestamp=stamp(),source='test-only',action='defender_disabled',message='isolated fixture',severity='high',external_id='identity',host='forged hostname')
        self.c.post('/api/agent/events',headers=self.headers(),json={'events':[event]})
        result=self.c.patch('/api/devices/'+self.did,headers=H,json=dict(name='Emily laptop',asset_tag='lab-01',location='Desk 1',assigned_to='Emily'))
        self.assertEqual(result.status_code,200,result.text)
        for path,field in [('/api/events','events'),('/api/alerts','alerts')]:
            item=self.c.get(path).json()[field][0];self.assertEqual(item['machine']['name'],'Emily laptop');self.assertEqual(item['machine']['id'],self.did);self.assertEqual(item['machine']['asset_tag'],'LAB-01')
        did,_=self.e.enroll(self.tenant,'Emily laptop','Windows')
        self.assertEqual(self.c.patch('/api/devices/'+did,headers=H,json={'asset_tag':'LAB-01'}).status_code,409)
        self.login('other')
        self.assertEqual(self.c.patch('/api/devices/'+self.did2,headers=H,json={'asset_tag':'LAB-01'}).status_code,200)

    def test_binding_replacement_and_revocation(self):
        iid=str(uuid.uuid4());clone=str(uuid.uuid4())
        self.assertEqual(self.heartbeat(iid=iid).status_code,200)
        self.assertEqual(self.heartbeat(iid=clone).status_code,409)
        self.assertEqual(self.network(self.snapshot(),iid=clone).status_code,409)
        self.assertEqual(self.heartbeat().status_code,409)
        replacement=self.c.post('/api/devices/'+self.did+'/replace-agent',headers=H,json={}).json()
        self.assertEqual(self.heartbeat(iid=iid).status_code,401)
        self.assertEqual(self.heartbeat(key=replacement['token'],iid=clone).status_code,200)
        d=self.c.get('/api/devices').json()[0]
        self.assertNotIn('credential',d);self.assertNotIn('installation_id',d)

    def test_network_paging_validation_pause_stale_and_tenant(self):
        self.heartbeat();self.assertEqual(self.network(self.snapshot(150)).status_code,200)
        result=self.c.get('/api/network').json();self.assertEqual(result['total'],150);self.assertEqual(len(result['connections']),100);self.assertFalse(result['devices'][0]['stale'])
        self.assertEqual(len(self.c.get('/api/network?offset=100').json()['connections']),50)
        self.assertEqual(self.c.get('/api/network?protocol=UDP').json()['total'],0)
        invalid=self.snapshot();invalid['connections'][0]['local_port']=99999
        self.assertEqual(self.network(invalid).status_code,400)
        self.assertEqual(self.network(self.snapshot(501)).status_code,400)
        old=self.snapshot();old['observed']=stamp(datetime.now(timezone.utc)-timedelta(hours=1))
        self.assertFalse(self.network(old).json()['accepted'])
        with self.db:self.db.execute('UPDATE device_network SET received=? WHERE device=?',(old['observed'],self.did))
        self.assertTrue(self.c.get('/api/network').json()['devices'][0]['stale'])
        self.c.patch('/api/devices/'+self.did,headers=H,json={'network':False})
        self.assertEqual(self.network(self.snapshot()).status_code,409)
        self.assertEqual(self.c.get('/api/network').json()['devices'][0]['snapshot_status'],'disabled')
        self.login('other');self.assertEqual(self.c.get('/api/network').json()['total'],0)

    def test_metadata_is_bounded_and_unavailable_is_explicit(self):
        self.assertEqual(self.heartbeat(metadata={'hostname':'real-host','interfaces':[]},components={'network':{'status':'limited','error':'permission denied','last_success':None}}).status_code,200)
        d=self.c.get('/api/fleet-health').json()['devices'][0]
        self.assertEqual(d['metadata']['hostname'],'real-host');self.assertEqual(d['components']['network']['status'],'limited')
        self.assertEqual(self.heartbeat(metadata={'interfaces':[{}]}).status_code,400)
        self.assertEqual(self.heartbeat(components={'invented':{'status':'ok'}}).status_code,400)

    def test_nine_agents_keep_distinct_evidence_and_contact(self):
        agents=[self.e.enroll(self.tenant,'Lab PC '+str(i),'Windows') for i in range(2,10)]+[(self.did,self.key)]
        def send(pair):
            did,key=pair
            with TestClient(self.app) as c:
                h=self.headers(key,str(uuid.uuid4()))
                self.assertEqual(c.post('/api/agent/heartbeat',headers=h,json=dict(backlog=0,checks={},error='')).status_code,200)
                events=[dict(timestamp=stamp(),source='test-only',action='defender_disabled',message='isolated concurrency fixture',severity='high',external_id=str(i),host='same-hostname') for i in range(20)]
                self.assertEqual(c.post('/api/agent/events',headers=h,json={'events':events}).json()['accepted'],20)
                self.assertEqual(c.post('/api/agent/network',headers=h,json=self.snapshot()).status_code,200)
        with ThreadPoolExecutor(max_workers=9) as pool:list(pool.map(send,agents))
        self.assertEqual(self.c.get('/api/fleet-health').json()['counts']['connected'],9)
        self.assertEqual(self.c.get('/api/events').json()['total'],180)
        self.assertEqual(self.c.get('/api/network').json()['total'],9)
        self.assertEqual(len({r[0] for r in self.db.execute('SELECT DISTINCT device FROM events')}),9)


class AgentHealthTests(unittest.TestCase):
    def test_heartbeat_continues_while_collection_is_blocked(self):
        with tempfile.TemporaryDirectory() as root:
            a=Agent(dict(url='http://127.0.0.1:8787',token='test-only'),root)
            entered=threading.Event();release=threading.Event();contact=threading.Event();stop=threading.Event()
            def blocked():entered.set();release.wait(3)
            def pulse():contact.set();stop.set()
            with patch.object(a,'collect',side_effect=blocked),patch.object(a,'pulse',side_effect=pulse):
                worker=threading.Thread(target=a.step,kwargs=dict(heartbeat=False,network=False));worker.start();self.assertTrue(entered.wait(1))
                heart=threading.Thread(target=a.heartbeat_loop,args=(stop,));heart.start()
                self.assertTrue(contact.wait(1));self.assertTrue(worker.is_alive());release.set();worker.join();heart.join()
            iid=a.config['installation_id'];a.db.close()
            b=Agent(dict(url='http://127.0.0.1:8787',token='test-only'),root)
            self.assertEqual(iid,b.config['installation_id']);b.db.close()

    def test_old_schema_migrates_without_losing_identity(self):
        with tempfile.TemporaryDirectory() as root:
            import sqlite3
            from pathlib import Path
            db=sqlite3.connect(Path(root)/'fleet.sqlite')
            db.execute("CREATE TABLE devices(id TEXT PRIMARY KEY,tenant TEXT,name TEXT,os TEXT,credential TEXT,enabled INTEGER DEFAULT 1,retired INTEGER DEFAULT 0,enrolled TEXT,last_seen TEXT,last_event TEXT,health TEXT DEFAULT 'waiting',detail TEXT DEFAULT '',checks TEXT DEFAULT '{}',backlog INTEGER DEFAULT 0,config TEXT)")
            db.execute("INSERT INTO devices(id,tenant,name,config) VALUES('preserved','lab','Existing PC',?)",(json.dumps(dict(offline_seconds=90,maintenance=False)),));db.commit();db.close()
            e=Engine(root)
            d=display_device(e.db.execute('SELECT * FROM devices').fetchone());self.assertEqual(d['id'],'preserved');self.assertEqual(d['asset_tag'],'');self.assertEqual(d['connection'],'waiting');e.close()


if __name__=='__main__':unittest.main()
