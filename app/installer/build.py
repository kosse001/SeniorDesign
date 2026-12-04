"""Rebuild the native launcher/installer from a prepared, pinned runtime.

Build prerequisites: Windows x64, .NET Framework C# compiler, official embedded
Python 3.13.17, pinned requirements installed in staging/runtime/Lib/site-packages,
and portable Inno Setup 7.1.1 in build-tools/inno. No runtime/user data is copied.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--test',action='store_true');args=p.parse_args()
    stage=ROOT/'staging';app=stage/'app';app.mkdir(parents=True,exist_ok=True)
    for folder in ('agent','backend','dist','third-party'):
        for source in (ROOT/folder).rglob('*'):
            if not source.is_file() or any(part in ('__pycache__','fleet-data','agent-data') for part in source.relative_to(ROOT).parts):continue
            if source.suffix in ('.db','.sqlite','.pem','.key','.log','.joblib'):raise RuntimeError('Runtime file found in source package: '+str(source))
            target=app/source.relative_to(ROOT);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
    for name in ('desktop.py','bootstrap.py','run.py','INSTALLATION.html','INSTALLER_VERIFICATION.md','README.md','ARCHITECTURE.md','BETA_AI.md','CLOSED_NETWORK.md','requirements-lock.txt','THIRD_PARTY_NOTICES.txt'):
        shutil.copy2(ROOT/name,app/name)
    (stage/'runtime/python313._pth').write_text('python313.zip\n.\nLib\\site-packages\n..\\app\nimport site\n')
    csc=Path(r'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe')
    subprocess.run([str(csc),'/nologo','/target:winexe','/platform:x64','/win32manifest:'+str(ROOT/'installer/app.manifest'),
                    '/reference:System.Windows.Forms.dll','/reference:System.Drawing.dll','/reference:System.Web.Extensions.dll',
                    '/out:'+str(stage/'NetworkKnight.exe'),str(ROOT/'installer/Launcher.cs')],check=True)
    subprocess.run([str(stage/'runtime/python.exe'),str(app/'desktop.py'),'doctor','--data',str(ROOT/'installer-test/build-check')],check=True)
    versions=subprocess.check_output([str(stage/'runtime/python.exe'),'-c','import importlib.metadata as m,json; print(json.dumps({d.metadata["Name"]:d.version for d in m.distributions()}))'],text=True)
    manifest=dict(runtime='Python 3.13.17 Windows x64',dependencies=json.loads(versions),requirements_sha256=hashlib.sha256((ROOT/'requirements-lock.txt').read_bytes()).hexdigest())
    (app/'BUILD_MANIFEST.json').write_text(json.dumps(manifest,indent=2))
    compiler=ROOT/'build-tools/inno/ISCC.exe'
    subprocess.run([str(compiler),'/Qp',*(['/DTestBuild=1'] if args.test else []),str(ROOT/'installer/NetworkKnight.iss')],check=True)
    output=ROOT/'installer-output'/('Network-Knight-Installer-Verification.exe' if args.test else 'Network-Knight-Beta-AI-Setup.exe')
    output.with_suffix('.sha256').write_text(hashlib.sha256(output.read_bytes()).hexdigest()+'  '+output.name+'\n')
    print('Built:',output,flush=True)


if __name__=='__main__':main()
