import unittest, os, sys, pathlib, tempfile, json, shutil, subprocess
from unittest.mock import patch
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import shai_mcp_transport as m, shai_service, app
class Tests(unittest.TestCase):
 def test_missing_config(self):
  with patch.dict(os.environ,{'SHAI_ENGINE_DIR':'','SHAI_WORKSPACE':''}):
   with self.assertRaises(ValueError):m.call('list')
 def test_existing_client_runner(self):
  # Actual RC2 client with simulated SDK, not real MCP transport.
  engine=pathlib.Path(os.environ['SHAI_TEST_ENGINE'])
  with tempfile.TemporaryDirectory() as d:
   root=pathlib.Path(d);shutil.copyfile(engine/'mcp_connection.py',root/'mcp_connection.py');shutil.copyfile(engine/'mcp_server.py',root/'mcp_server.py')
   (root/'mcp.py').write_text('''class StdioServerParameters:
 def __init__(self,**kw):self.kw=kw
class Client:
 def __init__(self,*a):pass
 async def __aenter__(self):return self
 async def __aexit__(self,*a):pass
 async def list_tools(self):return {'tools':[{'name':'p2_news_chat'}]}
 async def call_tool(self,name,arguments):
  import json
  assert name=='p2_news_chat'
  if arguments['messages'][-1]['role']=='tool':
   r=json.loads(arguments['messages'][-1]['content']);assert r['rows'][0]['KOR']==37880 and r['rows'][0]['JPN']==38340
   return {'structuredContent':{'message':{'content':'시험 초안'}}}
  return {'structuredContent':{'message':{'tool_calls':[{'function':{'name':'compare_statistics','arguments':{'code':'NY.GNP.PCAP.CD','start_year':2025,'end_year':2025}}}]}}}
''',encoding='utf-8')
   with patch.dict(os.environ,{'SHAI_ENGINE_DIR':d,'SHAI_WORKSPACE':d,'SHAI_P2_TRANSPORT':'mcp','PYTHONPATH':d}):
    self.assertEqual(m.call('list')['state'],'connected');r=shai_service.run(app.AGENT,'2025 GNI');self.assertEqual(r['mode'],'SHAI_DRAFT');self.assertEqual(r['approval'],'HELD')
 def test_tool_error(self):
  with tempfile.TemporaryDirectory() as d:
   for name in ['mcp_connection.py','mcp_server.py']:(pathlib.Path(d)/name).touch()
   with patch.dict(os.environ,{'SHAI_ENGINE_DIR':d,'SHAI_WORKSPACE':d}),patch('shai_mcp_transport.subprocess.run',return_value=subprocess.CompletedProcess([],0,json.dumps({'state':'tool_error'}),'')):
    with self.assertRaises(RuntimeError):m.request([],[])
if __name__=='__main__':unittest.main()
