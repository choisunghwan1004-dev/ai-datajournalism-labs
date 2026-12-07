import sys, pathlib, unittest, threading, urllib.request, json, sqlite3, tempfile
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import app
class Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.server=app.ThreadingHTTPServer(('127.0.0.1',0),app.Handler); threading.Thread(target=cls.server.serve_forever,daemon=True).start();cls.url='http://127.0.0.1:'+str(cls.server.server_port)
 @classmethod
 def tearDownClass(cls):cls.server.shutdown();cls.server.server_close()
 def get(self,path):
  with urllib.request.urlopen(self.url+path) as r:return json.load(r)
 def test_health_actual_budget(self):
  d=self.get("/api/health");self.assertEqual(d["status"],"ok");self.assertGreater(d["actual_values"],0)
  b=self.get("/api/household")["budget"];self.assertIsNone(b["KOR"][0]);self.assertEqual(sum(b["KOR"][1:]),1771105);self.assertEqual(sum(b["JPN"][1:]),173042)
 def test_catalog(self):
  groups=self.get('/api/catalog')['groups'];self.assertEqual(len(groups),10)
  for items in groups.values():
   self.assertTrue(items)
   for code,_,_ in items:self.assertEqual(len(self.get('/api/series?code='+code)['rows']),10)
 def test_household(self):
  d=self.get('/api/household');self.assertEqual(d['values']['total']['KOR'],1771105);self.assertEqual(d['values']['total']['JPN'],173042)
 def test_inventory(self):self.assertEqual(self.get('/api/inventory')['counts']['source_files'],21)
 def test_evidence(self):self.assertTrue(self.get('/api/evidence?code=NY.GDP.PCAP.CD'))
 def test_restricted(self):self.assertTrue(self.get('/api/series?code=OECD_HOURS')['restricted']);self.assertIn('보류',self.get('/api/article?code=OECD_HOURS')['text'])
 def test_review(self):
  code='NY.GDP.PCAP.CD';text=self.get('/api/article?code='+code)['text'];p={'code':code,'text':text,'confirmed':True}
  def post(path,p):
   with urllib.request.urlopen(urllib.request.Request(self.url+path,data=json.dumps(p).encode(),headers={'Content-Type':'application/json'})) as r:return json.load(r)
  d=post('/api/review',p);self.assertEqual(len(d['rules']),30);self.assertFalse(d['eligible']);p['text']+=' 999999';self.assertEqual(post('/api/review',p)['rules'][8]['status'],'FAIL')
  with tempfile.TemporaryDirectory() as tmp:
   root=pathlib.Path(tmp);(root/'data').mkdir();self.assertEqual(app.publish(root,p,d)['status'],'HELD');self.assertEqual(sqlite3.connect(root/'data/editorial.sqlite').execute('select count(*) from review_log').fetchone()[0],1)
 def test_db(self):
  with app.connect() as c:self.assertEqual(c.execute('pragma integrity_check').fetchone()[0],'ok');self.assertFalse(c.execute('pragma foreign_key_check').fetchall())
 def test_html_csv(self):
  with urllib.request.urlopen(self.url+'/') as r:self.assertIn('팩트체크 30종',r.read().decode())
  with urllib.request.urlopen(self.url+'/api/csv?code=NY.GDP.PCAP.CD') as r:self.assertIn('year,KOR,JPN',r.read().decode())
if __name__=='__main__':unittest.main(verbosity=2)
