"""Build a first-time-user release with three top-level items and no nested ZIPs."""
import hashlib
import shutil
from pathlib import Path, PurePosixPath
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile
from package_source import main as package_source

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'installer-output'
INSTALLER = '01 - INSTALL NETWORK KNIGHT.exe'
START = '02 - START HERE.txt'
EXTRAS = 'Extras'

INSTRUCTIONS = '''WELCOME TO NETWORK KNIGHT BETA 2

INSTALL ONCE
1. If you are viewing this inside a ZIP, right-click the ZIP and choose
   Extract All. Open the extracted folder.
2. Double-click "01 - INSTALL NETWORK KNIGHT" (Application).
   Windows may hide the .exe ending; that is normal.
3. Follow setup. Keep automatic startup at Windows sign-in selected.
4. Open Network Knight from your desktop or Start menu.

FIRST SETUP
On your main computer, choose "Central server + this computer's agent".
Enter a lab name, create your username and password, then click
"Save setup and start monitoring". Your browser opens after the agent checks in.

If port 8787 is already in use, choose 8788 or stop the older server first.
On additional computers, choose Agent only and use the enrollment details
provided by your administrator. See Extras/Help for the network setup guide.

AFTER THAT
Use the Network Knight desktop or Start menu shortcut. You do not need to
run the installer again or open any Python files. Monitoring starts when
you sign in to Windows; the control window shows its status and errors.

WHAT IS EXTRAS?
Optional help and developer source code. You can ignore this folder to install.
Everything needed to run the included monitoring components is in the installer.
No CMD, separate Python installation or extra download is required.

This is an unsigned beta. Some Windows Security logs require administrator
access. Uninstall keeps saved logs. Optional Ollama models are not bundled.
'''

SOURCE_MAP = '''# Network Knight Beta 2 - developer source

This folder is for development. To install the application, return to the
release's main folder and run **01 - INSTALL NETWORK KNIGHT.exe**.

| Location | Purpose |
| --- | --- |
| `src/` | React dashboard and styles |
| `backend/` | FastAPI server, database, detection rules and AI processing |
| `backend/tests/` | Backend and setup checks |
| `agent/` | Real device log collection and server communication |
| `installer/` | Native Windows launcher, installer and packaging scripts |
| `desktop.py` | Setup and background monitoring host |
| `tools/` | Developer utilities and lab certificate setup |
| `public/`, `dist/` | Static assets and built dashboard |
| `requirements-lock.txt`, `package-lock.json` | Python and frontend dependencies |
| `README.md` | Architecture reference and rebuild instructions |

The source directory structure is preserved so imports and build commands still
work. Runtime data, enrollment credentials, developer dependencies and test
installers are excluded. Packaging scripts expect a prepared runtime/toolchain;
the setup executable already bundles the end-user dependencies.

Beta 2 remains the tested Beta AI installer build. This layout change does not
alter detection behavior, installed application naming or existing data paths.
'''


def main():
    package_source()
    exe = OUT / 'Network-Knight-Beta-AI-Setup.exe'
    digest = hashlib.sha256(exe.read_bytes()).hexdigest()
    target = OUT / 'Network Knight Beta 2.zip'
    with ZipFile(target, 'w', ZIP_DEFLATED) as bundle:
        # Extract All opens directly to the installer, without a wrapper folder.
        bundle.write(exe, INSTALLER, compress_type=ZIP_STORED)
        bundle.writestr(START, INSTRUCTIONS)
        bundle.writestr(EXTRAS + '/Verification/SHA256SUMS.txt', digest + '  ../../' + INSTALLER + '\n')
        for name in ('QUICK_START.md', 'CHANGELOG.md', 'INSTALLATION.html', 'CLOSED_NETWORK.md', 'ARCHITECTURE.md', 'BETA_AI.md', 'THIRD_PARTY_NOTICES.txt', 'INSTALLER_VERIFICATION.md'):
            content = (ROOT / name).read_text(encoding='utf-8')
            content = content.replace('Network-Knight-Beta-AI-Setup.exe', INSTALLER)
            content = content.replace('NETWORK KNIGHT · BETA AI · INSTALLER 1', 'NETWORK KNIGHT · BETA 2')
            bundle.writestr(EXTRAS + '/Help/' + name, content)
        with ZipFile(OUT / 'Network-Knight-Beta-AI-Installer-Source.zip') as source:
            for item in source.infolist():
                if item.is_dir():
                    continue
                relative = PurePosixPath(item.filename)
                assert relative.parts[0] == 'Network-Knight-Beta-Installer'
                assert '..' not in relative.parts
                bundle.writestr(EXTRAS + '/Developer Source/' + '/'.join(relative.parts[1:]), source.read(item))
        bundle.writestr(EXTRAS + '/Developer Source/SOURCE MAP.md', SOURCE_MAP)
    with ZipFile(target) as bundle:
        assert bundle.testzip() is None
        assert hashlib.sha256(bundle.read(INSTALLER)).hexdigest() == digest
        names = bundle.namelist()
        assert len(names) == len(set(names))
        assert {name.split('/')[0] for name in names} == {INSTALLER, START, EXTRAS}
        assert not any(name.lower().endswith('.zip') for name in names)
        assert sum(name.lower().endswith('.exe') for name in names) == 1
    release = ROOT.parent / 'Releases' / 'Beta 2'
    release.mkdir(parents=True, exist_ok=True)
    shutil.copy2(target, release / target.name)
    print('Verified single download:', release / target.name)
    print('Top level:', INSTALLER, '|', START, '|', EXTRAS)
    print('Files:', len(names), '| Bytes:', target.stat().st_size)


if __name__ == '__main__':
    main()
