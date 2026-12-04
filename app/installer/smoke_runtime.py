"""Real local Windows collector test in an isolated folder. No startup registry writes."""
import argparse,json,os,secrets,socket,sqlite3,subprocess,time,urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--home',default=str(ROOT/'staging'));args=parser.parse_args()
    home=Path(args.home).resolve();data=ROOT/'installer-test'/'runtime-data';data.mkdir(parents=True,exist_ok=True)
    environment=dict(os.environ,NK_DESKTOP_DATA=str(data))
    native=home/'NetworkKnight.exe';python=home/'runtime/python.exe';script=home/'app/desktop.py'
    with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    config=dict(role='server',company='Installer verification',username='verify-admin',password=secrets.token_urlsafe(24),port=port,shared=False)
    reply=subprocess.run([str(python),str(script),'configure','--data',str(data)],input=json.dumps(config),capture_output=True,text=True,check=True)
    assert json.loads(reply.stdout)['ok']
    def launch(*args):
        p=subprocess.run([str(native),*args],env=environment,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),timeout=200)
        assert p.returncode==0,(args,p.returncode)
    def state():
        try:return json.loads((data/'status.json').read_text())
        except (OSError,ValueError):return {}
    def wait_for(predicate,timeout=90):
        deadline=time.monotonic()+timeout
        while time.monotonic()<deadline:
            value=state()
            if predicate(value):return value
            time.sleep(1)
        raise AssertionError(state())
    try:
        launch('--background')
        first=wait_for(lambda s:s.get('state') in ('running','attention') and s.get('last_contact'))
        with urllib.request.urlopen('http://127.0.0.1:'+str(port)+'/api/health',timeout=5) as response:health=json.load(response)
        assert health['ml_enabled'] and health['desktop_instance']
        launch('--background');time.sleep(3);assert state()['pid']==first['pid'],'Duplicate host was launched'
        print('PASS: native background startup, verified heartbeat, AI libraries, duplicate-start protection',flush=True)
        # Wait for genuine OS collection to complete; source failures must be visible.
        value=wait_for(lambda s:s.get('collectors',{}).get('windows',{}).get('status') in ('ok','error','limited'))
        print('Real Windows source status:',value['collectors']['windows']['status'],flush=True)
        deadline=time.monotonic()+60
        count=0
        while time.monotonic()<deadline and not count:
            with sqlite3.connect(data/'server/fleet.sqlite') as db:count=db.execute('SELECT COUNT(*) FROM events').fetchone()[0]
            if not count:time.sleep(1)
        assert count>0,'No genuine Windows records collected'
        print('Real retained events:',count,flush=True)
        launch('--stop');assert state()['state']=='stopped';assert (data/'server/fleet.sqlite').exists()
        print('PASS: stop and preserved database',flush=True)
        with socket.socket() as conflict:
            conflict.bind(('127.0.0.1',port));conflict.listen()
            launch('--background');error=wait_for(lambda s:s.get('state')=='error' and 'already in use' in s.get('message',''))
            print('PASS: busy port is reported without stopping another process',flush=True)
        # Same command used by the sign-in entry. No sign-out/reboot is performed.
        time.sleep(2);launch('--background');second=wait_for(lambda s:s.get('state') in ('running','attention') and s.get('pid')!=first['pid'])
        assert second['pid']!=first['pid']
        print('PASS: restart via sign-in command; no interactive terminal required',flush=True)
    finally:
        launch('--stop')


if __name__=='__main__':main()
