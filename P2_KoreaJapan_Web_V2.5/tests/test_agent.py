import sys,pathlib,unittest,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import app
from agent_evaluation import evaluate
class AgentTests(unittest.TestCase):
 def test_golden(self):
  r=evaluate(app.AGENT);self.assertEqual(r['passed'],20,r)
 def test_document(self):self.assertTrue(app.AGENT.documents('가계동향')['documents'])
 def test_missing(self):self.assertIn('확인 불가',app.AGENT.guided('2025년 출산율 비교')['answer'])
 def test_bad_range(self):
  with self.assertRaises(ValueError):app.AGENT.compare('NY.GNP.PCAP.CD',2025,2020)
 def test_forbidden(self):
  with self.assertRaises(ValueError):app.AGENT.execute('delete_database',{})
 def test_loop_mock(self):
  calls=[]
  def mock(p,k):
   calls.append(p)
   if len(calls)==1:return {'output':[{'type':'function_call','name':'compare_statistics','arguments':'{"code":"NY.GNP.PCAP.CD","start_year":2025,"end_year":2025}','call_id':'test1'}]}
   self.assertIn('37880',p['input'][-1]['output']);return {'output':[{'type':'message','content':[{'type':'output_text','text':'2025년 한국 37880 [NY.GNP.PCAP.CD:2025:KOR]'}]}]}
  d=app.AGENT.run('GNI','mock','gpt-4.1-mini',transport=mock);self.assertEqual(d['mode'],'AGENT');self.assertEqual(len(calls),2);self.assertEqual(d['approval'],'HELD')
 def test_loop_limit(self):
  def mock(p,k):return {'output':[{'type':'function_call','name':'search_indicators','arguments':'{"query":"GNI"}','call_id':str(len(p['input']))}]}
  d=app.AGENT.run('GNI','mock','gpt-4.1-mini',transport=mock);self.assertEqual(len(d['trace']),5);self.assertIn('확인 불가',d['answer'])
if __name__=='__main__':unittest.main(verbosity=2)
