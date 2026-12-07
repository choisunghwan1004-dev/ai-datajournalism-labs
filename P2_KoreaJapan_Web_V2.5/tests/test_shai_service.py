import unittest,sys,pathlib,json,os,threading,tempfile,urllib.request
from unittest.mock import patch
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import app,shai_service
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
class Tests(unittest.TestCase):
 def test_real_db_tool(self):
  def mock(messages,tools):
   if len(messages)==2:return {'message':{'role':'assistant','tool_calls':[{'function':{'name':'compare_statistics','arguments':{'code':'NY.GNP.PCAP.CD','start_year':2025,'end_year':2025}}}]}}
   d=json.loads(messages[-1]['content']);self.assertEqual(d['rows'][0]['KOR'],37880);self.assertEqual(d['rows'][0]['JPN'],38340);return {'message':{'content':'시험 초안'}}
  r=shai_service.run(app.AGENT,'2025 GNI',transport=mock);self.assertEqual(r['mode'],'SHAI_DRAFT');self.assertEqual(r['approval'],'HELD')
 def test_no_evidence(self):self.assertEqual(shai_service.run(app.AGENT,'x',transport=lambda *_:{'message':{'content':'unsupported'}})['mode'],'SHAI_HELD')
 def test_forbidden(self):self.assertEqual(shai_service.run(app.AGENT,'x',transport=lambda *_:{'message':{'tool_calls':[{'function':{'name':'delete_database','arguments':{}}}]}})['mode'],'SHAI_ERROR')
 def test_missing_token(self):
  with patch.dict(os.environ,{'REA_ENGINE_TOKEN':''}):self.assertEqual(shai_service.run(app.AGENT,'GNI')['mode'],'SHAI_ERROR')
 def test_remote_block(self):
  with patch.dict(os.environ,{'SHAI_P2_GATEWAY':'https://example.org','REA_ENGINE_TOKEN':'x'*24}):
   with self.assertRaises(ValueError):shai_service.request([],[])
if __name__=='__main__':unittest.main(verbosity=2)
