import sys, pathlib, threading, urllib.request, json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import app
from playwright.sync_api import sync_playwright
root=app.ROOT
server=app.ThreadingHTTPServer(('127.0.0.1',0),app.Handler);threading.Thread(target=server.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 for mode in ['server','offline']:
  if mode=='server':
   def bridge(path,options):
    try:
     with urllib.request.urlopen(urllib.request.Request(url+path,data=options.get('body','').encode() if options.get('body') else None,headers=options.get('headers',{}),method=options.get('method','GET'))) as r:return {'status':r.status,'body':r.read().decode()}
    except urllib.error.HTTPError as e:return {'status':e.code,'body':e.read().decode()}
   page.expose_function('backendBridge',bridge)
   page.route('http://p2.test/**',lambda route:route.fulfill(status=200,content_type='text/html',body=(root/'index.html').read_text().replace('<script src="data/offline_data.js"></script>','').replace('<script>','<script>window.fetch=async (path,opts={})=>{const r=await window.backendBridge(path,opts);return {ok:r.status>=200&&r.status<300,status:r.status,json:async()=>JSON.parse(r.body)}};</script><script>',1)) if route.request.url=='http://p2.test/' else route.abort())
   page.set_content((root/'index.html').read_text().replace('<script src="data/offline_data.js"></script>','').replace('<script>','<script>window.fetch=async (path,opts={})=>{const r=await window.backendBridge(path,opts);return {ok:r.status>=200&&r.status<300,status:r.status,json:async()=>JSON.parse(r.body)}};</script><script>',1))
  else:
   page=b.new_page(viewport={"width":1440,"height":1000});errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
   page.add_init_script((root/'data/offline_data.js').read_text());page.set_content((root/'index.html').read_text().replace('<script src="data/offline_data.js"></script>', '<script>'+ (root/'data/offline_data.js').read_text().replace('</script','<\\/script')+'</script>').replace("location.protocol!=='file:'",'false'))
  
  try:page.locator('#analysisSummary').filter(has_text='조건 분석 결과').wait_for(timeout=4000)
  except Exception:
   print('DEBUG',mode,errors,page.locator('#connection').inner_text(),page.locator('#analysisSummary').inner_text(),page.evaluate('typeof window.P2DATA'),flush=True);raise
  assert page.locator('#chart svg circle').count()>0
  page.select_option('#fromYear','2020');page.select_option('#toYear','2023');page.click('#load');page.wait_for_function("document.querySelectorAll('#table tr').length===4 && document.querySelector('#analysisSummary').textContent.includes('2020 ~ 2023')")
  code=page.locator('#indicator').input_value();expected=[r for r in app.series(code)['rows'] if 2020<=r['year']<=2023];assert len(expected)==4
  for r,row in zip(expected,page.locator('#table tr').all()):
   assert str(r['year'])==row.locator('td').first.inner_text()
   for i,k in enumerate(['KOR','JPN'],1):
    if r[k] is not None:assert abs(float(row.locator('td').nth(i).inner_text().replace(',',''))-r[k])<.001
  for typ,sel in [('bar','rect'),('scatter','circle'),('heat','rect'),('line','circle')]:
   page.select_option('#chartType',typ);assert page.locator('#chart svg '+sel).count()>0
  assert not page.locator('#csvSave').is_disabled();page.screenshot(path=str(root/'documents/screens/08_condition_analysis.png'),full_page=True)
  page.select_option('#fromYear','2025');page.wait_for_function("document.querySelector('#analysisSummary').textContent.includes('늦을 수')");assert page.locator('#csvSave').is_disabled();assert page.locator('#chart svg').count()==0
  page.select_option('#fromYear','2016');page.select_option('#toYear','2025');page.click('#load');page.locator('#analysisSummary').filter(has_text='조건 분석 결과').wait_for()
  page.click('[data-tab=news]');page.click('#makeDraft');assert '2025' in page.locator('#article').input_value();page.click('#evidenceLoad');page.locator('#evidenceResult strong').first.wait_for()
  page.click('[data-tab=living]');page.locator('#budgetChart').filter(has_text='생활비 항목별 구성비').wait_for();assert '1,771,105' in page.locator('#budgetK').inner_text();page.fill('#K0','3000000');page.click('#calculateBudget');assert '59.037%' in page.locator('#budgetK').inner_text();page.screenshot(path=str(root/'documents/screens/09_budget_result.png'),full_page=True)
  page.click('[data-tab=policy]');page.click('#makePolicy');assert '정책 검토 초안' in page.locator('#policyText').input_value()
  if mode=='server':
   page.click('[data-tab=sources]');page.select_option('#dbTable','household_kr');page.fill('#dbKeyword','소비지출');page.click('#dbLoad');page.locator('#dbStatus').filter(has_text='SQLite 실제 조회').wait_for();assert page.locator('#dbRows tbody tr').count()>0;page.screenshot(path=str(root/'documents/screens/10_db_rows.png'),full_page=True)
  assert not errors,errors
  print('PASS',mode,'actual DB values, date filter, four charts, invalid range/save disabled, draft, evidence, budget and policy',flush=True)
 b.close()
server.shutdown();server.server_close()
