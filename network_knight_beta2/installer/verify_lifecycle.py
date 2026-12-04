"""Exercise only the TestBuild installer in a workspace directory; preserve real startup settings."""
import json
import os
import sqlite3
import subprocess
import sys
import time
import winreg
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEST = ROOT / 'installer-test'
HOME = TEST / 'installed'
DATA = TEST / 'runtime-data'
RUN = r'Software\Microsoft\Windows\CurrentVersion\Run'
TEST_VALUE = 'NetworkKnightBetaInstallerVerification'
ENV = dict(os.environ, NK_DESKTOP_DATA=str(DATA))


def value(name):
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN) as key:
            return winreg.QueryValueEx(key, name)[0]
    except FileNotFoundError:
        return None


def run(args, timeout=240):
    subprocess.run([str(a) for a in args], env=ENV, check=True, timeout=timeout,
                   creationflags=subprocess.CREATE_NO_WINDOW)


def status():
    try:
        return json.loads((DATA / 'status.json').read_text())
    except (OSError, ValueError):
        return {}


def wait(predicate, timeout=90):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if predicate():
            return
        time.sleep(1)
    raise AssertionError(status())


def count():
    with sqlite3.connect(DATA / 'server/fleet.sqlite') as db:
        return db.execute('SELECT COUNT(*) FROM events').fetchone()[0]


def main():
    original = value('NetworkKnightBeta')
    assert value(TEST_VALUE) is None, 'A previous verification startup entry needs cleanup first.'
    setup = ROOT / 'installer-output/Network-Knight-Installer-Verification.exe'
    install = [setup, '/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART', '/NOICONS', '/TASKS=autostart',
               '/DIR=' + str(HOME), '/LOG=' + str(TEST / 'install-lifecycle.log')]
    uninstaller = HOME / 'unins000.exe'
    try:
        run(install)
        assert (HOME / 'NetworkKnight.exe').exists()
        expected = '"' + str(HOME / 'NetworkKnight.exe') + '" --background'
        assert value(TEST_VALUE) == expected, value(TEST_VALUE)
        run([HOME / 'NetworkKnight.exe', '--check', TEST / 'installed-dependencies.json'])
        print('PASS: self-contained install, dependency check and exact sign-in registration', flush=True)
        run([sys.executable, ROOT / 'installer/smoke_runtime.py', '--home', HOME], timeout=420)
        before = count()
        previous = status().get('pid')
        # Invoke the exact registered startup command, without signing out the user.
        subprocess.run(value(TEST_VALUE), env=ENV, check=True, creationflags=subprocess.CREATE_NO_WINDOW)
        wait(lambda: status().get('state') in ('running', 'attention') and status().get('pid') != previous)
        run(install)  # Upgrade must stop the running host before replacing its files.
        assert status()['state'] == 'stopped'
        assert count() >= before
        print('PASS: upgrade stops the running host and retains accounts/logs', flush=True)
        # Catch a Stop request immediately after launch, before Python finishes importing.
        run([HOME / 'NetworkKnight.exe', '--background'])
        run([HOME / 'NetworkKnight.exe', '--stop'])
        assert status()['state'] == 'stopped'
        print('PASS: immediate Start then Stop has no orphan monitoring process', flush=True)
    finally:
        if uninstaller.exists():
            run([uninstaller, '/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART', '/LOG=' + str(TEST / 'uninstall-lifecycle.log')])
            wait(lambda: not (HOME / 'NetworkKnight.exe').exists(), timeout=60)
        assert value(TEST_VALUE) is None, 'Verification startup entry was not removed.'
        assert value('NetworkKnightBeta') == original, 'Existing production startup setting changed.'
    assert (DATA / 'server/fleet.sqlite').exists() and count() >= before
    assert status()['state'] == 'stopped'
    print('PASS: uninstall removes the test app/startup entry, keeps logs, and preserves existing startup settings', flush=True)


if __name__ == '__main__':
    main()
