"""Download pinned wheels on a connected staging PC and package a clean offline build."""
import argparse
import hashlib
import json
import platform
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
EXCLUDE={'.git','.venv','node_modules','__pycache__','fleet-data','data','agent-data','verification-local','certs','wheelhouse','.pytest_cache'}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--package-only',action='store_true',help='Repackage an existing downloaded wheelhouse without network access')
    parser.add_argument('--python-version',default=f'{sys.version_info.major}.{sys.version_info.minor}')
    parser.add_argument('--platform',default='win_amd64' if sys.platform=='win32' else 'manylinux2014_x86_64')
    parser.add_argument('--output',default=str(ROOT.parent.parent/'Network_Knight_AlphaBuild5_Offline.zip'))
    args=parser.parse_args();wheels=ROOT/'wheelhouse';wheels.mkdir(exist_ok=True)
    manifest=wheels/'manifest.json'
    target=dict(python=args.python_version,platform=args.platform)
    if manifest.exists() and json.loads(manifest.read_text())['target']!=target:
        raise RuntimeError('This folder contains packages for a different target. Prepare each target in its own clean extracted build folder.')
    command=[sys.executable,'-m','pip','download','--disable-pip-version-check','--only-binary=:all:','--dest',str(wheels),
             '--python-version',args.python_version,'--platform',args.platform,'--implementation','cp','--abi','cp'+args.python_version.replace('.',''),'-r',str(ROOT/'requirements-lock.txt')]
    if not args.package_only:subprocess.run(command,check=True)
    elif not manifest.exists():raise RuntimeError("Download the wheelhouse first")
    files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in wheels.glob('*.whl')}
    manifest.write_text(json.dumps(dict(target=target,files=files),indent=2))
    output=Path(args.output).resolve();output.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED) as archive:
        for folder in ('agent','backend','src','dist','public','tools','deployment'):
            for path in (ROOT/folder).rglob('*'):
                if not path.is_file():continue
                relative=path.relative_to(ROOT)
                if any(part in EXCLUDE for part in relative.parts) or path.suffix.lower() in ('.db','.sqlite','.log','.pem','.key','.pfx','.pyc','.zip'):continue
                archive.write(path,'network_knight_alphabuild5/'+relative.as_posix())
        for path in ROOT.iterdir():
            if path.is_file() and path.name in ('.gitignore','README.md','ARCHITECTURE.md','VERIFICATION.md','CLOSED_NETWORK.md','bootstrap.py','run.py','package.json','package-lock.json','requirements.txt','requirements-lock.txt','agent-requirements.txt','index.html','tsconfig.json','vite.config.ts') or path.is_file() and path.suffix=='.cmd':
                archive.write(path,'network_knight_alphabuild5/'+path.name)
        for path in wheels.iterdir():
            if path.suffix=='.whl' or path.name=='manifest.json':archive.write(path,'network_knight_alphabuild5/wheelhouse/'+path.name)
    print('Offline bundle:',output)
    print('Target:',target,'| Include a matching offline Python installer separately. No runtime logs, credentials or certificates are included.')

if __name__=='__main__':main()
