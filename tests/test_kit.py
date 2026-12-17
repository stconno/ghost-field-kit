import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from zipfile import ZipFile

from runtime import server
from tools.build import build, ROOT


class Kit(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.app = build(self.root / 'app.pyz')

    def run_app(self, *args, success=True):
        result = subprocess.run([sys.executable, self.app, *args], capture_output=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)

    def test_rebuild_and_manual(self):
        self.assertEqual(self.app.read_bytes(), build(self.root/'two.pyz').read_bytes())
        dest = self.root/'preview'
        self.run_app('preview', dest)
        self.run_app('verify', dest)
        self.run_app('preview', dest, success=False)
        pdf = 'Ghost_Interface_User_Manual.pdf'
        embedded = re.search(rb"atob\('([^']+)'", (dest/'matrix.html').read_bytes())[1]
        self.assertEqual(base64.b64decode(embedded), (ROOT/'builder'/pdf).read_bytes())
        with ZipFile(self.app) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(archive.read(pdf), (dest/pdf).read_bytes())
        (dest/pdf).write_bytes(b'changed')
        self.run_app('verify', dest, success=False)

    def test_hotspots(self):
        profiles = []
        for name in ('a', 'b'):
            folder = self.root/name
            self.run_app('network', folder)
            profile = next(folder.rglob('*.nmconnection'))
            self.assertEqual(profile.stat().st_mode & 0o777, 0o600)
            password = re.search('(?m)^psk=(.+)$', profile.read_text())[1]
            self.assertIn(password, (folder/'PAIRING-PRIVATE.html').read_text())
            self.assertNotIn(password, next(folder.rglob('matrix.html')).read_text())
            profiles.append(password)
        self.assertNotEqual(*profiles)

    def test_stage(self):
        source, output = self.root/'input', self.root/'out'
        tree = source/'rootfs'
        paths = ['home/ghost/Ghost-Field-Kit/runtime/' + n for n in
                 ['ghost_api.py', 'ghost_web.py', 'Ghost_Field_Kit_V2_Matrix_AO_RF_Spectrum.html']]
        paths += ['home/ghost/llama.cpp/build/bin/llama-server','home/ghost/ghostenv/bin/python',
                  'sample.gguf','sample.zim','sample.pmtiles']
        paths += [f'etc/systemd/system/ghost-{s}.service' for s in ['web','api','model','nomad']]
        for name in paths:
            p = tree/name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text('test only')
        def checksum():
            (source/'SHA256.json').write_text(json.dumps({
                str(p.relative_to(source)):hashlib.sha256(p.read_bytes()).hexdigest()
                for p in source.rglob('*') if p.is_file() and p.name != 'SHA256.json'}))
        checksum()
        self.run_app('stage', source, output, success=False)
        (source/'FAMILY-REVIEWED').write_text('approved')
        (tree/'history.db').touch()
        checksum()
        self.run_app('stage', source, output, success=False)
        (tree/'history.db').unlink()
        checksum()
        self.run_app('stage', source, output)
        self.run_app('verify', output)
        self.assertTrue((output/'rootfs/opt/ghost-tablet/Ghost_Interface_User_Manual.pdf').is_file())

    def test_gps(self):
        self.assertEqual(server.position(dict(mode=1)), {'fix': False})
        self.assertFalse(server.position({'class':'TPV','mode':3,'lat':95,'lon':2})['fix'])
        fix = server.position({'class':'TPV','mode':3,'lat':0,'lon':2,'speed':10,'altMSL':10})
        self.assertEqual((fix['speed_mph'],fix['alt_ft']), (22.4,32.8))

    def test_http(self):
        with server.create_server(b'GHOST API CONNECTED', port=0) as srv:
            thread = threading.Thread(target=srv.serve_forever, daemon=True)
            thread.start()
            try:
                base = 'http://127.0.0.1:' + str(srv.server_port)
                def get(path, body=None, **headers):
                    with urlopen(Request(base+path, body, headers), timeout=3) as r:
                        return r.read()
                self.assertIn(b'DEMO CHAT', get('/matrix'))
                self.assertEqual(json.loads(get('/health'))['mode'],'demo')
                self.assertFalse(json.loads(get('/api/gps'))['fix'])
                with self.assertRaises(HTTPError) as ctx:
                    get('/health', Origin='https://example.com')
                self.assertEqual(ctx.exception.code,403)
                def chat():
                    return get('/chat',b'{"message":"Hello"}',**{'Content-Type':'application/json'})
                self.assertIn(b'Demo only', chat())
                srv.live = True
                with patch.object(server,'model',return_value={'choices':[{'message':{'content':'ok'}}]}):
                    self.assertEqual(json.loads(chat())['reply'],'ok')
                with patch.object(server,'model',side_effect=OSError):
                    self.assertEqual(json.loads(get('/health'))['status'],'limited')
            finally:
                srv.shutdown()
                thread.join()
