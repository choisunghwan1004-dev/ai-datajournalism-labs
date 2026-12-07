import sys,pathlib,threading,urllib.request,urllib.error,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import app
from playwright.sync_api import sync_playwright
s=app.ThreadingHTTPServer(('127.0.0.1',0),app.Handler);threading.Thread(target=s.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{s.server_port}'
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  # Try real HTTP page navigation; this runtime may restrict browser loopback.
  mode='direct HTTP'
  try:page.goto(url,timeout=7000);page.locator('#analysisSummary').filter(has_text='조건 분석 결과').wait_for(timeout=7000)
  except Exception:
   mode='HTTP bridge'
   def bridge(path,options):
    try:
     with urllib.request.urlopen(urllib.request.Request(url+path,data=options.get('body','').encode() if options.get('body') else None,headers=options.get('headers',{}),method=options.get('method','GET'))) as r:return {'status':r.status,'body':r.read().decode()}
    except urllib.error.HTTPError as e:return {'status':e.code,'body':e.read().decode()}
   page.expose_function('backendBridge',bridge)
   html=(app.ROOT/'index.html').read_text().replace('<script src="data/offline_data.js"></script>','').replace('<script>','<script>window.fetch=async(path,opts={})=>{const r=await window.backendBridge(path,opts);return {ok:r.status>=200&&r.status<300,status:r.status,json:async()=>JSON.parse(r.body)}};</script><script>',1)
   page.set_content(html);page.locator('#analysisSummary').filter(has_text='조건 분석 결과').wait_for(timeout=10000)
  assert page.locator('#chart svg').count()>0
  page.select_option('#group',label='소득');page.select_option('#indicator',value='NY.GNP.PCAP.CD');page.click('[data-tab=statwork]');page.click('#statRun');page.locator('#statOutput').filter(has_text='35688').wait_for(timeout=10000);assert page.locator('#statTable tr').count()==11
  page.screenshot(path=str(app.ROOT/'documents/screens/12_stat_v21.png'))
  page.select_option('#fromYear',value='2023');page.click('#statRun');page.locator('#statStatus').filter(has_text='2023~2025').wait_for(timeout=10000);assert page.locator('#statTable tr').count()==4
  page.select_option('#fromYear',value='2025');page.select_option('#statMethod',value='correlation');page.click('#statRun');page.locator('#statStatus').filter(has_text='분석 차단').wait_for(timeout=10000)
  page.click('[data-tab=agent]');page.fill('#agentQuestion','2025년 1인당 GNI 비교');page.click('#agentRun');page.locator('#agentAnswer').filter(has_text='37,880').wait_for(timeout=8000)
  assert not errors,errors
  print('PASS:',mode,'기존 그래프, 실제 DB 10년 분석, 조건 변경, 분석 차단, 기존 에이전트');b.close()
finally:s.shutdown();s.server_close()
