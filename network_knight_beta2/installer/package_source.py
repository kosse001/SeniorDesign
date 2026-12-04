"""Create a source archive without private runtime data or developer dependencies."""
import hashlib
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent.parent
EXCLUDED = {'.git', '.venv', 'node_modules', '__pycache__', 'staging', 'build-tools',
            'installer-output', 'installer-test', 'fleet-data', 'agent-data', 'data', 'certs'}
OUTPUT = ROOT / 'installer-output/Network-Knight-Beta-AI-Installer-Source.zip'


def main():
    paths = []
    for source in ROOT.rglob('*'):
        relative = source.relative_to(ROOT)
        if any(part in EXCLUDED for part in relative.parts) or not source.is_file():
            continue
        if source.suffix in ('.pyc', '.db', '.sqlite', '.pem', '.key', '.pfx', '.log', '.joblib', '.zip') or source.name.startswith('.env'):
            raise RuntimeError('Unexpected runtime/private file: ' + str(relative))
        paths.append(source)
    with ZipFile(OUTPUT, 'w', ZIP_DEFLATED) as archive:
        for source in sorted(paths):
            archive.write(source, 'Network-Knight-Beta-Installer/' + source.relative_to(ROOT).as_posix())
    with ZipFile(OUTPUT) as archive:
        assert archive.testzip() is None
        assert len(archive.infolist()) == len(paths)
    OUTPUT.with_suffix('.sha256').write_text(hashlib.sha256(OUTPUT.read_bytes()).hexdigest() + '  ' + OUTPUT.name + '\n')
    print('Source archive:', OUTPUT, '| Files:', len(paths), '| Bytes:', OUTPUT.stat().st_size)


if __name__ == '__main__':
    main()
