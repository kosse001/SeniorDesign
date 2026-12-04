"""Packaged Windows setup and background monitoring. No shell commands or seeded events."""
import argparse
import json
import logging
from logging.handlers import RotatingFileHandler
import os
from pathlib import Path
import platform
import socket
import ssl
import sys
import threading
import time
import uuid
from datetime import datetime, timezone
import urllib.request

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))


def atomic(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(value, indent=2), encoding='utf-8')
    os.replace(tmp, path)


def now():
    return datetime.now(timezone.utc).isoformat()


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def dependencies():
    import fastapi, uvicorn, psutil, sklearn, numpy, scipy, joblib
    return dict(python=platform.python_version(), fastapi=fastapi.__version__, sklearn=sklearn.__version__, numpy=numpy.__version__, psutil=psutil.__version__)


def text(data, key, required=True, limit=256):
    value = data.get(key, '')
    if not isinstance(value, str) or len(value) > limit or (required and not value.strip()):
        raise ValueError('Enter a valid ' + key.replace('_', ' ') + '.')
    return value if key == 'password' else value.strip()


def imported_certificate(data, folder, key):
    value = text(data, key, False, 2048)
    if not value:
        return ''
    path = Path(value).resolve()
    content = path.read_bytes()
    if len(content) > 131072 or b'-----BEGIN ' not in content:
        raise ValueError('Choose a PEM certificate/key file for ' + key + '.')
    destination = folder / 'certificates' / (key + '.pem')
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(content)
    return str(destination)


def configure(folder, data):
    folder.mkdir(parents=True, exist_ok=True)
    guard = acquire(folder)
    try:
        return configure_locked(folder, data)
    finally:
        guard.close()


def configure_locked(folder, data):
    """Passwords arrive through stdin, never arguments, logs or saved plain text."""
    from backend.fleet_core import Engine
    from agent.knight_agent import validate_url
    dependencies()
    folder.mkdir(parents=True, exist_ok=True)
    role = data.get('role')
    if role not in ('server', 'agent'):
        raise ValueError('Choose Central server or Agent.')
    old = load(folder / 'settings.json') if (folder / 'settings.json').exists() else {}
    if old and old['role'] != role:
        raise ValueError('This installation is already configured for another role. Use a separate computer, or back up and reset its local configuration first.')
    config = dict(role=role, version='beta-ai-installer-1')
    if role == 'server':
        try:
            port = int(data.get('port', 8787))
        except (ValueError, TypeError):
            raise ValueError('Port must be a number between 1024 and 65535.')
        if not 1024 <= port <= 65535:
            raise ValueError('Port must be between 1024 and 65535.')
        shared = data.get('shared') is True
        hostname = text(data, 'hostname') if shared else '127.0.0.1'
        if '/' in hostname or ':' in hostname or any(c.isspace() for c in hostname):
            raise ValueError('Server hostname must be a DNS name or IPv4 address, without a URL or port.')
        with socket.socket() as probe:
            try:
                probe.bind(('0.0.0.0' if shared else '127.0.0.1', port))
            except OSError:
                raise ValueError(f'Port {port} is already in use. Stop the older server or choose another port, such as 8788. No running server was stopped.')
        config.update(port=port, host='0.0.0.0' if shared else '127.0.0.1', hostname=hostname)
        for key in ('cert_file', 'key_file', 'ca_file'):
            config[key] = imported_certificate(data, folder, key) if shared else ''
        if shared:
            if not all(config[k] for k in ('cert_file', 'key_file', 'ca_file')):
                raise ValueError('Shared servers require server certificate, private key and trusted CA PEM files. See the closed-network guide.')
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            context.load_cert_chain(config['cert_file'], config['key_file'])
            ssl.create_default_context(cafile=config['ca_file'])
        config['url'] = ('https' if shared else 'http') + '://' + hostname + ':' + str(port)
        engine = Engine(folder / 'server')
        try:
            owner = engine.db.execute('SELECT tenant FROM users WHERE owner=1 LIMIT 1').fetchone()
            if not owner:
                company = text(data, 'company', limit=120)
                username = text(data, 'username', limit=120)
                password = text(data, 'password')
                if not 12 <= len(password) <= 256:
                    raise ValueError('Use an administrator password of 12–256 characters.')
                tenant = engine.create_company(company, username, password, owner=True)
            else:
                tenant = owner[0]
            agent_file = folder / 'agent' / 'config.json'
            if agent_file.exists():
                agent_config = load(agent_file)
            else:
                device, token = engine.enroll(tenant, platform.node() or 'This computer', 'Windows' if os.name == 'nt' else platform.system())
                agent_config = dict(device=device, token=token)
            agent_config.update(url=config['url'], ca_file=config['ca_file'])
            atomic(agent_file, agent_config)
        finally:
            engine.close()
    else:
        url = validate_url(text(data, 'url', limit=2048))
        if not url.startswith('https://'):
            raise ValueError('A remote agent needs an HTTPS server address.')
        token = text(data, 'token', limit=512)
        ca = imported_certificate(data, folder, 'ca_file')
        context = ssl.create_default_context(cafile=ca or None)
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=context))
        try:
            with opener.open(url + '/api/health', timeout=5) as response:
                health = json.load(response)
            if health.get('name') != 'Network Knight':
                raise ValueError('The address does not identify a Network Knight server.')
        except (OSError, ValueError) as exc:
            raise ValueError('Cannot verify this server. Check its address, certificate, firewall and whether it is running. ' + str(exc)[:180])
        config['url'] = url
        atomic(folder / 'agent' / 'config.json', dict(url=url, token=token, ca_file=ca))
    atomic(folder / 'settings.json', config)
    return dict(ok=True, message='Setup saved. Your existing records are retained.', url=config['url'])


def acquire(folder):
    f = (folder / 'runtime.lock').open('a+b')
    f.write(b'0'); f.flush(); f.seek(0)
    try:
        if os.name == 'nt':
            import msvcrt
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        f.close()
        raise ValueError('Monitoring is already running. Stop it before changing setup.')
    return f


def run(folder):
    folder.mkdir(parents=True, exist_ok=True)
    try:
        guard = acquire(folder)
    except ValueError:
        return 0  # A second shortcut/logon launch must not disturb the active instance.
    status = dict(state='starting', message='Starting monitoring...', pid=os.getpid(), updated=now())
    handler = RotatingFileHandler(folder / 'launcher.log', maxBytes=2_000_000, backupCount=3, encoding='utf-8')
    logging.basicConfig(handlers=[handler], level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    stop = threading.Event(); agent = None; server = None; engine = None; threads = []
    try:
        atomic(folder / 'status.json', status)
        versions = dependencies()
        config = load(folder / 'settings.json')
        status.update(role=config['role'], url=config['url'], versions=versions)
        if os.name == 'nt':
            import ctypes
            status['administrator'] = bool(ctypes.windll.shell32.IsUserAnAdmin())
        from agent.knight_agent import Agent
        if config['role'] == 'server':
            import uvicorn
            from backend.fleet import create_app
            with socket.socket() as check:
                try:
                    check.bind((config['host'], config['port']))
                except OSError:
                    raise ValueError(f"Port {config['port']} is already in use. Open Setup and choose a different port, or stop your older server.")
            api = create_app(folder / 'server', allowed_hosts=['localhost', '127.0.0.1', config['hostname']], secure=bool(config['cert_file']))
            engine = api.state.engine
            if not engine.db.execute('SELECT 1 FROM users WHERE owner=1').fetchone():
                raise ValueError('Administrator setup is incomplete. Open Setup first.')
            api.state.desktop_instance = str(uuid.uuid4())
            server = uvicorn.Server(uvicorn.Config(api, host=config['host'], port=config['port'], ssl_certfile=config['cert_file'] or None,
                                                  ssl_keyfile=config['key_file'] or None, access_log=False, proxy_headers=False, log_config=None))
            thread = threading.Thread(target=server.run, daemon=True); thread.start(); threads.append(thread)
            for _ in range(100):
                if server.started: break
                if not thread.is_alive(): raise ValueError('The server did not start. See launcher.log for the startup error.')
                time.sleep(.1)
            if not server.started: raise ValueError('The server did not become ready within 10 seconds.')
        agent = Agent(load(folder / 'agent' / 'config.json'), folder / 'agent')
        for target in (agent.heartbeat_loop, agent.network_loop):
            thread = threading.Thread(target=target, args=(stop,), daemon=True); thread.start(); threads.append(thread)
        def collection():
            while not stop.is_set() and not agent.revoked.is_set():
                try:
                    agent.step(heartbeat=False, network=False)
                except Exception as exc:
                    agent.error = 'Collection/upload failed: ' + str(exc)[:800]
                    logging.exception('Collector operation failed')
                stop.wait(10)
        thread = threading.Thread(target=collection, daemon=True); thread.start(); threads.append(thread)
        while not (folder / 'stop.request').exists():
            if agent.revoked.is_set() and config['role'] == 'agent':
                raise ValueError('The agent credential was rejected or belongs to another installation. Stop monitoring, correct the credential in Setup, and start again.')
            if server is not None and not threads[0].is_alive():
                raise ValueError('The monitoring server stopped unexpectedly. See launcher.log, then restart monitoring.')
            contact_age = (datetime.now(timezone.utc) - datetime.fromisoformat(agent.last_contact)).total_seconds() if agent.last_contact else None
            contact = contact_age is not None and contact_age < 45
            reports = dict(agent.components)
            source_errors = ' | '.join(name + ': ' + r.get('error', r['status']) for name,r in reports.items() if r['status'] in ('error','limited'))
            problem = agent.contact_error or agent.error or source_errors
            if agent.revoked.is_set():
                state, message = 'attention', 'The local agent credential was rejected. The central dashboard remains available for managing the other computers. Correct the local agent credential before restarting collection.'
            elif not contact:
                state, message = 'waiting', 'Waiting for a verified agent check-in. ' + (problem or 'The server may still be starting.')
            elif problem:
                state, message = 'attention', 'Connected, but some sources need attention: ' + problem
            else:
                state, message = 'running', 'Monitoring is connected. Open Agent health in the dashboard for individual collector results.'
            status.update(state=state, message=message, updated=now(), last_contact=agent.last_contact, queued=agent.queued(),
                          server_running=bool(server and server.started), collectors=dict(agent.components))
            atomic(folder / 'status.json', status)
            if stop.wait(2): break
        status.update(state='stopping', message='Stopping monitoring and saving queued records.', updated=now()); atomic(folder / 'status.json', status)
    except Exception as exc:
        logging.exception('Monitoring startup/runtime error')
        status.update(state='error', message=str(exc)[:1600], updated=now())
        atomic(folder / 'status.json', status)
    finally:
        stop.set()
        if server: server.should_exit = True
        for thread in threads: thread.join(timeout=30)
        if not any(thread.is_alive() for thread in threads):
            if agent: agent.db.close()
            if engine: engine.close()
        if status['state'] != 'error':
            status.update(state='stopped', message='Monitoring stopped. Saved logs and queued records are retained.', updated=now())
        status['server_running'] = False
        atomic(folder / 'status.json', status)
        guard.close(); handler.close()
    return 1 if status['state'] == 'error' else 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=['configure', 'run', 'doctor'])
    parser.add_argument('--data', required=True)
    args = parser.parse_args()
    folder = Path(args.data).resolve()
    if args.command == 'run': return run(folder)
    try:
        result = dict(ok=True, versions=dependencies()) if args.command == 'doctor' else configure(folder, json.load(sys.stdin))
        print(json.dumps(result)); return 0
    except Exception as exc:
        print(json.dumps(dict(ok=False, message=str(exc)[:1600]))); return 1


if __name__ == '__main__':
    raise SystemExit(main())
