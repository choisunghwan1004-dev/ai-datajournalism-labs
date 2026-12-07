import sys,pathlib,unittest,threading,urllib.request,urllib.error,json,statistics,hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import app,stat_adapter
class Integration(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.server=app.ThreadingHTTPServer(('127.0.0.1',0),app.Handler);threading.Thread(target=cls.server.serve_forever,daemon=True).start();cls.url='http://127.0.0.1:'+str(cls.server.server_port)
 @classmethod
 def tearDownClass(cls):cls.server.shutdown();cls.server.server_close()
 def get(self,path):
  with urllib.request.urlopen(self.url+path) as r:return json.load(r)
 def test_database(self):
  with app.connect() as c:
   self.assertEqual(c.execute('pragma integrity_check').fetchone()[0],'ok');self.assertEqual(c.execute('select count(*) from observations').fetchone()[0],197736)
   for table in ['household_kr','household_jp','supplemental_observations','housing_kr']:
    self.assertGreater(c.execute('select count(*) from '+table).fetchone()[0],0)
 def test_actual_series_all_methods(self):
  with app.connect() as c:
   raw=c.execute("select year,country_code,value from recent_10_years where indicator_code='NY.GNP.PCAP.CD' order by year,country_code").fetchall()
  lookup={(r[0],r[1]):r[2] for r in raw};self.assertEqual(len(lookup),20)
  for method in stat_adapter.METHODS:
   with self.subTest(method=method):
    d=self.get('/api/stat?code=NY.GNP.PCAP.CD&method='+method);self.assertEqual(d['source'],'SQLite');self.assertEqual(d['result']['status'],'executed');self.assertEqual(len(d['raw']),10)
    for r in d['raw']:
     for k in ('KOR','JPN'):self.assertEqual(r[k],lookup[(r['year'],k)])
    self.assertTrue(d['insight']['validation'])
    if method=='summary':self.assertAlmostEqual(d['result']['summary']['평균'],statistics.mean(lookup[(y,'KOR')] for y in range(2016,2026)))
 def test_conditions(self):
  d=self.get('/api/stat?code=NY.GNP.PCAP.CD&from=2023&to=2025&country=JPN&method=summary');self.assertEqual([r['year'] for r in d['raw']],[2023,2024,2025]);self.assertAlmostEqual(d['result']['summary']['평균'],statistics.mean(r['JPN'] for r in d['raw']))
 def test_rejections(self):
  for q in ['code=OECD_HOURS&method=correlation','code=NY.GNP.PCAP.CD&method=welch','code=NY.GNP.PCAP.CD&method=correlation&from=2025&to=2025','code=bogus','from=2025&to=2016']:
   with self.subTest(q=q),self.assertRaises(urllib.error.HTTPError) as ctx:self.get('/api/stat?'+q)
   self.assertEqual(ctx.exception.code,400)
 def test_agent_tool(self):
  calls=[]
  def mock(p,k):
   calls.append(p)
   if len(calls)==1:
    self.assertIn('analyze_statistics',[t['name'] for t in p['tools']]);return {'output':[{'type':'function_call','name':'analyze_statistics','arguments':json.dumps(dict(code='NY.GNP.PCAP.CD',start_year=2016,end_year=2025,method='summary',country='KOR')),'call_id':'a'}]}
   self.assertIn('35688.0',p['input'][-1]['output']);return {'output':[{'type':'message','content':[{'type':'output_text','text':'평균 35688 USD'}]}]}
  d=app.AGENT.run('GNI 평균','mock','gpt-4.1-mini',transport=mock);self.assertEqual(d['trace'][0]['result']['result']['summary']['평균'],35688);self.assertEqual(d['approval'],'HELD')
if __name__=='__main__':unittest.main(verbosity=2)
