from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import hashlib
import json
import sys
import bootstrap


class BootstrapTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(dir='backend/tests')
        self.root=Path(self.tmp.name).resolve()
        python=self.root/'.venv'/('Scripts/python.exe' if bootstrap.os.name=='nt' else 'bin/python')
        python.parent.mkdir(parents=True)
        python.touch()

    def tearDown(self): self.tmp.cleanup()

    def test_verified_install_launches_without_network_or_reinstall(self):
        with patch.object(bootstrap,'ROOT',self.root), patch.object(bootstrap,'dependencies_ready',return_value=True), \
             patch.object(bootstrap.sys,'argv',['bootstrap.py','--no-browser']), \
             patch.object(bootstrap.subprocess,'run') as install, patch.object(bootstrap.subprocess,'call',return_value=0) as start:
            self.assertEqual(bootstrap.main(),0)
            install.assert_not_called()
            self.assertIn('--no-browser',start.call_args.args[0])

    def test_install_failure_never_reports_or_launches_monitoring(self):
        with patch.object(bootstrap,'ROOT',self.root), patch.object(bootstrap,'dependencies_ready',return_value=False), \
             patch.object(bootstrap.sys,'argv',['bootstrap.py']), \
             patch.object(bootstrap.subprocess,'run',side_effect=subprocess.CalledProcessError(1,'pip')), \
             patch.object(bootstrap.subprocess,'call') as start:
            with self.assertRaises(subprocess.CalledProcessError):bootstrap.main()
            start.assert_not_called()

    def test_offline_uses_local_packages_and_never_a_package_index(self):
        wheels=self.root/'wheelhouse';wheels.mkdir()
        (wheels/'manifest.json').write_text(json.dumps({'target':{'python':f'{sys.version_info.major}.{sys.version_info.minor}','platform':'win_amd64'},'files':{}}))
        with patch.object(bootstrap,'ROOT',self.root),patch.object(bootstrap,'dependencies_ready',side_effect=[False,True]),patch.object(bootstrap.sys,'argv',['bootstrap.py','--offline','--agent','--setup-only']),patch.object(bootstrap.subprocess,'run') as install,patch.object(bootstrap.subprocess,'call') as start:
            self.assertEqual(bootstrap.main(),0)
            command=install.call_args.args[0]
            self.assertIn('--no-index',command);self.assertIn('--find-links',command);self.assertIn('agent-requirements.txt',command);start.assert_not_called()

    def test_missing_changed_or_wrong_target_packages_fail_before_install(self):
        wheels=self.root/'wheelhouse';wheels.mkdir();package=wheels/'test.whl';package.write_bytes(b'original')
        manifest={'target':{'python':f'{sys.version_info.major}.{sys.version_info.minor}','platform':'win_amd64'},'files':{'test.whl':hashlib.sha256(b'original').hexdigest()}}
        (wheels/'manifest.json').write_text(json.dumps(manifest))
        with patch.object(bootstrap,'ROOT',self.root):
            bootstrap.verify_wheelhouse()
            package.write_bytes(b'changed')
            with self.assertRaisesRegex(RuntimeError,'changed'):bootstrap.verify_wheelhouse()
            manifest['target']['python']='0.0';(wheels/'manifest.json').write_text(json.dumps(manifest))
            with self.assertRaisesRegex(RuntimeError,'needs Python'):bootstrap.verify_wheelhouse()


if __name__=='__main__':unittest.main()
