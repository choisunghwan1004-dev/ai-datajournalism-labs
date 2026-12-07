"""Real RC2 gateway and real P2 DB, simulated Ollama only. Supply patched engine directory."""
import os,sys,json,threading,tempfile,pathlib,unittest,urllib.request,urllib.error
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from unittest.mock import patch
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import app,shai_service
class Model(BaseHTTPRequestHandler):
 def reply(self,d):
  b=json.dumps(d).encode();self.send_response(200);self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def do_GET(self):self.reply({'models':[{'name':'test-local','size':1}]})
 def do_POST(self):
  p=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
  if p['messages'][-1]['role']=='tool':
   data=json.loads(p['messages'][-1]['content']);assert data['rows'][0]['KOR']==37880 and data['rows'][0]['JPN']==38340
   m={'role':'assistant','content':'시험 초안: 한국 37,880, 일본 38,340'}
  else:m={'role':'assistant','tool_calls':[{'function':{'name':'compare_statistics','arguments':{'code':'NY.GNP.PCAP.CD','start_year':2025,'end_year':2025}}}]}
  self.reply({'done':True,'message':m})
class Test(unittest.TestCase):
 def test_gateway(self):
  sys.path.insert(0,os.environ['SHAI_TEST_ENGINE']);from server import serve
  model=ThreadingHTTPServer(('127.0.0.1',0),Model);threading.Thread(target=model.serve_forever,daemon=True).start()
  try:
   with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,{'REA_ENGINE_TOKEN':'test-only-'+('x'*24),'SHAI_P2_MODEL':'test-local','SHAI_P2_OLLAMA':f'http://127.0.0.1:{model.server_port}'}):
    gw=serve(tmp,0);threading.Thread(target=gw.serve_forever,daemon=True).start()
    try:
     with patch.dict(os.environ,{'SHAI_P2_TRANSPORT':'http','SHAI_P2_GATEWAY':f'http://127.0.0.1:{gw.server_port}'}):
      p2=ThreadingHTTPServer(('127.0.0.1',0),app.Handler);threading.Thread(target=p2.serve_forever,daemon=True).start()
      try:
       req=urllib.request.Request(f'http://127.0.0.1:{p2.server_port}/api/agent',data=json.dumps({'question':'2025 GNI','mode':'agent'}).encode(),headers={'Content-Type':'application/json'})
       with urllib.request.urlopen(req) as r:d=json.load(r)
       self.assertEqual(d['mode'],'SHAI_DRAFT');self.assertIn('37,880',d['answer']);self.assertEqual(d['approval'],'HELD');self.assertEqual(d['trace'][0]['result']['rows'][0]['JPN'],38340)
       with self.assertRaises(urllib.error.HTTPError) as e:urllib.request.urlopen(f'http://127.0.0.1:{gw.server_port}/api/engine/capabilities')
       self.assertEqual(e.exception.code,401)
      finally:p2.shutdown();p2.server_close()
    finally:gw.shutdown();gw.server_close()
  finally:model.shutdown();model.server_close()
if __name__=='__main__':unittest.main(verbosity=2)
