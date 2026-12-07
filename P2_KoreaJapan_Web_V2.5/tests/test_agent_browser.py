import sys,pathlib,threading,urllib.request,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import app
from playwright.sync_api import sync_playwright
s=app.ThreadingHTTPServer(('127.0.0.1',0),app.Handler);threading.Thread(target=s.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{s.server_port}'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 def bridge(path,options):
  try:
   with urllib.request.urlopen(urllib.request.Request(url+path,data=options.get('body','').encode() if options.get('body') else None,headers=options.get('headers',{}),method=options.get('method','GET'))) as r:return {'status':r.status,'body':r.read().decode()}
  except urllib.error.HTTPError as e:return {'status':e.code,'body':e.read().decode()}
 page.expose_function('backendBridge',bridge)
 html=(app.ROOT/'index.html').read_text().replace('<script src="data/offline_data.js"></script>','').replace('<script>','<script>window.fetch=async (path,opts={})=>{const r=await window.backendBridge(path,opts);return {ok:r.status>=200&&r.status<300,status:r.status,json:async()=>JSON.parse(r.body)}};</script><script>',1)
 page.set_content(html)
 page.locator('#analysisSummary').filter(has_text='조건 분석 결과').wait_for(timeout=8000)
 assert page.locator('#chart svg').count()>0
 page.click('[data-tab=agent]');page.fill('#agentQuestion','2025년 1인당 GNI 비교');page.click('#agentRun');page.locator('#agentAnswer').filter(has_text='37,880').wait_for(timeout=8000)
 assert page.locator('#agentTrace table tbody tr').count()==1
 page.click('#agentEval');page.locator('#agentEvaluation').filter(has_text='20/20').wait_for(timeout=8000)
 page.screenshot(path=str(app.ROOT/'documents/screens/11_agent_v20.png'),full_page=False)
 assert not errors,errors
 print('PASS: 기존 분석 그래프, 새 탭, 실제 DB 결과 표, 20/20 평가 UI (HTTP 중계 방식)')
 b.close()
s.shutdown()
