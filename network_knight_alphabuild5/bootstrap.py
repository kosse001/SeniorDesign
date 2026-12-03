"""One entry point: create the local environment, install dependencies, start everything."""
import argparse
import hashlib
import json
import platform
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

def dependencies_ready(python, requirements='requirements-lock.txt'):
    check = "import importlib.metadata as m, pathlib; rows=pathlib.Path("+repr(requirements)+").read_text().splitlines(); assert all(m.version(n)==v for line in rows if line.strip() and not line.startswith('#') for n,v in [line.split('==',1)])"
    return subprocess.run([str(python), '-c', check], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0

def verify_wheelhouse():
    folder=ROOT/'wheelhouse'
    manifest=folder/'manifest.json'
    if not manifest.exists():raise RuntimeError('Offline bundle manifest missing. Prepare a complete bundle first.')
    data=json.loads(manifest.read_text())
    target=data['target']
    if target['python']!=f'{sys.version_info.major}.{sys.version_info.minor}':
        raise RuntimeError('This offline bundle needs Python '+target['python']+'. Use that interpreter or prepare a matching bundle.')
    if target['platform']=='win_amd64' and (sys.platform!='win32' or platform.machine().lower() not in ('amd64','x86_64')):
        raise RuntimeError('This offline bundle targets 64-bit Windows.')
    for name,expected in data['files'].items():
        if Path(name).name!=name:raise RuntimeError('Invalid offline package name')
        path=folder/name
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
            raise RuntimeError('Offline package missing or changed: '+name)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--setup-only',action='store_true')
    parser.add_argument('--offline',action='store_true',help='Install only from the included wheelhouse; never contact a package index')
    parser.add_argument('--agent',action='store_true',help='Install and start the endpoint agent instead of the server')
    args, runtime_args=parser.parse_known_args()
    if sys.version_info < (3,10):
        raise RuntimeError('Python 3.10 or newer is required; Python 3.11+ is recommended.')
    python=ROOT/'.venv'/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    print('Network Knight - setup and start',flush=True)
    if not python.exists():
        print('[1/3] Creating the project Python environment...',flush=True)
        subprocess.run([sys.executable,'-m','venv',str(ROOT/'.venv')],check=True,cwd=ROOT)
    else:print('[1/3] Python environment found.',flush=True)
    requirements='agent-requirements.txt' if args.agent else 'requirements-lock.txt'
    if not dependencies_ready(python,requirements):
        offline=args.offline or (ROOT/'wheelhouse').is_dir()
        if offline and not (ROOT/'wheelhouse').is_dir():raise RuntimeError('Offline wheelhouse missing. Prepare the offline bundle on an internet-connected computer first.')
        print('[2/3] Installing from the included offline packages...' if offline else '[2/3] Installing required packages from the package index...',flush=True)
        if offline:verify_wheelhouse()
        command=[str(python),'-m','pip','install','--disable-pip-version-check','-r',requirements]
        if offline:command+=['--no-index','--find-links',str(ROOT/'wheelhouse')]
        subprocess.run(command,check=True,cwd=ROOT)
        if not dependencies_ready(python,requirements):raise RuntimeError('Package verification failed. Check that offline wheels match this operating system and Python version.')
    else:print('[2/3] Required packages verified; no installation needed.',flush=True)
    if args.setup_only:
        print('Setup complete. Use Start-Agent.cmd for an agent or Start-Network-Knight.cmd for the server.',flush=True)
        return 0
    print('[3/3] Starting the agent...' if args.agent else '[3/3] Starting the dashboard and local agent...',flush=True)
    return subprocess.call([str(python),'agent/knight_agent.py' if args.agent else 'run.py',*runtime_args],cwd=ROOT)

if __name__=='__main__':
    try:sys.exit(main())
    except KeyboardInterrupt:
        print('Network Knight was stopped by you.',flush=True)
        sys.exit(0)
    except (OSError,RuntimeError,subprocess.CalledProcessError) as exc:
        print('SETUP/START FAILED:',exc,flush=True)
        print('Check Python installation, internet access and the error above. No monitoring success is assumed.',flush=True)
        sys.exit(1)
