"""Installer setup tests use temporary directories and no real startup registrations."""
import json
import socket
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import desktop


class DesktopTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.folder=Path(self.temp.name)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        self.config=dict(role='server',company='Installer test',username='test-admin',password='temporary-test-password',port=port,shared=False)
        self.deps=patch.object(desktop,'dependencies',return_value={'sklearn':'test'});self.deps.start()
    def tearDown(self):self.deps.stop();self.temp.cleanup()

    def test_first_setup_persists_hash_and_local_agent_without_plain_password(self):
        result=desktop.configure(self.folder,self.config);self.assertTrue(result['ok'])
        settings=desktop.load(self.folder/'settings.json');self.assertEqual(settings['role'],'server');self.assertNotIn('password',settings)
        agent=desktop.load(self.folder/'agent/config.json');self.assertTrue(agent['token']);self.assertEqual(agent['url'],result['url'])
        from backend.fleet_core import Engine,password_ok
        e=Engine(self.folder/'server');user=e.db.execute('SELECT * FROM users').fetchone()
        self.assertTrue(password_ok(self.config['password'],user['password']));self.assertNotEqual(user['password'],self.config['password']);e.close()

    def test_reconfigure_retains_admin_and_device_identity(self):
        desktop.configure(self.folder,self.config);first=desktop.load(self.folder/'agent/config.json')
        desktop.configure(self.folder,dict(self.config,password='',username=''))
        self.assertEqual(first,desktop.load(self.folder/'agent/config.json'))

    def test_busy_port_is_reported_without_creating_account(self):
        with socket.socket() as s:
            s.bind(('127.0.0.1',0));s.listen()
            with self.assertRaisesRegex(ValueError,'already in use'):desktop.configure(self.folder,dict(self.config,port=s.getsockname()[1]))
        self.assertFalse((self.folder/'settings.json').exists())

    def test_short_password_and_invalid_ports_are_rejected(self):
        for values in [dict(password='short'),dict(port='bad'),dict(port=80)]:
            with self.assertRaises(ValueError):desktop.configure(self.folder,dict(self.config,**values))
        self.assertFalse((self.folder/'settings.json').exists())

    def test_setup_cannot_modify_running_installation(self):
        guard=desktop.acquire(self.folder)
        try:
            with self.assertRaisesRegex(ValueError,'already running'):desktop.configure(self.folder,self.config)
        finally:guard.close()

    def test_agent_rejects_plain_http_and_role_changes(self):
        with self.assertRaisesRegex(ValueError,'HTTPS'):desktop.configure(self.folder,dict(role='agent',url='http://127.0.0.1:8787',token='test'))
        desktop.configure(self.folder,self.config)
        with self.assertRaisesRegex(ValueError,'another role'):desktop.configure(self.folder,dict(role='agent',url='https://localhost:8787',token='test'))

    def test_shared_server_requires_certificates(self):
        with self.assertRaisesRegex(ValueError,'require server certificate'):desktop.configure(self.folder,dict(self.config,shared=True,hostname='192.0.2.10'))

    def test_missing_ai_dependency_fails_setup_visibly(self):
        with patch.object(desktop,'dependencies',side_effect=ImportError('scikit-learn unavailable')):
            with self.assertRaises(ImportError):desktop.configure(self.folder,self.config)
        self.assertFalse((self.folder/'settings.json').exists())


if __name__=='__main__':unittest.main()
