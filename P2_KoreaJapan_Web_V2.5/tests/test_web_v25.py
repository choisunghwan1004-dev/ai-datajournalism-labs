import base64, json, os, pathlib, sys, threading, unittest, urllib.request, urllib.error
from unittest.mock import patch
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from web_start import create_server
class WebTest(unittest.TestCase):
    def setUp(self):
        self.env=patch.dict(os.environ, {'WEB_PUBLIC_HOST':'demo.example.test','WEB_USER':'tester','WEB_PASSWORD':'local-test-only-123456789'})
        self.env.start(); self.addCleanup(self.env.stop)
        self.server=create_server(0); threading.Thread(target=self.server.serve_forever,daemon=True).start()
        self.addCleanup(self.server.server_close); self.addCleanup(self.server.shutdown)
        self.url=f'http://127.0.0.1:{self.server.server_port}'
        self.auth='Basic '+base64.b64encode(b'tester:local-test-only-123456789').decode()
    def req(self,path,auth=True,headers=None,data=None):
        h={'Authorization':self.auth} if auth else {}; h.update(headers or {})
        return urllib.request.urlopen(urllib.request.Request(self.url+path,headers=h,data=data),timeout=15)
    def test_auth(self):
        with self.assertRaises(urllib.error.HTTPError) as e:self.req('/',auth=False)
        self.assertEqual(e.exception.code,401)
        with self.assertRaises(urllib.error.HTTPError) as e:self.req('/api/health',headers={'Authorization':'Basic bad!'})
        self.assertEqual(e.exception.code,401)
    def test_real_data(self):
        with self.req('/') as r:self.assertIn('통계 워크벤치',r.read().decode())
        with self.req('/api/health') as r:self.assertEqual(json.load(r)['counts']['observations'],197736)
        with self.req('/api/series?code=NY.GNP.PCAP.CD') as r:
            d=json.load(r); self.assertEqual((d['rows'][-1]['KOR'],d['rows'][-1]['JPN']),(37880,38340))
        with self.req('/api/stat?code=NY.GNP.PCAP.CD&method=summary') as r:self.assertEqual(len(json.load(r)['raw']),10)
    def test_invalid_host_and_cross_site(self):
        with self.assertRaises(urllib.error.HTTPError) as e:self.req('/',headers={'Host':'untrusted.example.test'})
        self.assertEqual(e.exception.code,403)
        with self.assertRaises(urllib.error.HTTPError) as e:self.req('/api/agent',headers={'Origin':'https://untrusted.example.test','Content-Type':'application/json'},data=b'{}')
        self.assertEqual(e.exception.code,403)
    def test_reverse_proxy(self):
        with self.req('/api/health',headers={'Host':'demo.example.test'}) as r:self.assertEqual(r.status,200)
        with self.req('/api/agent',headers={'Host':'demo.example.test','Origin':'https://demo.example.test','Content-Type':'application/json'},data=json.dumps({'question':'2025 GNI','mode':'guided'}).encode()) as r:self.assertEqual(r.status,200)
    def test_weak_password(self):
        with patch.dict(os.environ,{'WEB_PASSWORD':'weak'}):
            with self.assertRaises(ValueError):create_server(0)
if __name__=='__main__':unittest.main(verbosity=2)
