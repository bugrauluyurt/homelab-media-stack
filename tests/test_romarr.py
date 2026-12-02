import json
import os
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def services(profiles):
    env = {k: v for k, v in os.environ.items() if not k.startswith('COMPOSE_')}
    env.update(COMPOSE_PROFILES=profiles, DATA_ROOT='/tmp/roms-data', CONFIG_ROOT='/tmp/roms-config')
    return json.loads(subprocess.check_output(
        ['docker', 'compose', '--env-file', '.env.example', '-f', 'docker-compose.yml',
         'config', '--format', 'json'], cwd=ROOT, env=env, text=True))['services']


class RomarrComposeTests(unittest.TestCase):
    def test_separate_profile_and_loopback(self):
        self.assertNotIn('romarr', services('games'))
        selected = services('roms')
        self.assertNotIn('questarr', selected)
        service = selected['romarr']
        self.assertEqual(service['profiles'], ['roms'])
        self.assertGreater(int(service['mem_limit']), 0)
        self.assertRegex(service['image'], r'^ghcr\.io/blizzhacker/romarr:\d+\.\d+\.\d+$')
        self.assertEqual(len(service['ports']), 1)
        port = service['ports'][0]
        self.assertEqual((port['host_ip'], str(port['published']), port['target']),
                         ('127.0.0.1', '6868', 6868))
        self.assertNotIn('network_mode', service)
        self.assertNotIn('depends_on', service)

    def test_manual_import_uses_isolated_read_only_inbox(self):
        service = services('roms')['romarr']
        env = service['environment']
        self.assertEqual(env['ROMARR_INSTALL_PROFILE'], 'lite')
        self.assertEqual(env['LIBRARY_KIND'], 'folder')
        self.assertEqual(env['LIBRARY_PATH'], '/roms')
        self.assertNotIn('ROMARR_AUTH', env)
        self.assertNotIn('ROMARR_PASSWORD', env)
        mounts = {v['target']: v for v in service['volumes']}
        self.assertEqual({target: v['source'] for target, v in mounts.items()}, {
            '/config': '/tmp/roms-config/romarr',
            '/roms': '/tmp/roms-data/media/roms',
            '/downloads': '/tmp/roms-data/romarr/inbox',
            '/staging': '/tmp/roms-data/romarr/staging',
        })
        self.assertTrue(mounts['/downloads']['read_only'])
        self.assertFalse(mounts['/staging'].get('read_only', False))
        self.assertTrue(all(not v['bind'].get('create_host_path', False) for v in mounts.values()))
