import sys,pathlib,threading,urllib.request,urllib.error
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import app
from playwright.sync_api import sync_playwright
root=app.ROOT
server=app.ThreadingHTTPServer(('127.0.0.1',0),app.Handler);threading.Thread(target=server.serve_forever,daemon=True).start()
url='http://127.0.0.1:'+str(server.server_port)
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=browser.new_page(viewport={'width':1280,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));
 def bridge(path,options):
  try:
   with urllib.request.urlopen(urllib.request.Request(url+path,data=options.get('body','').encode() if options.get('body') else None,headers=options.get('headers',{}),method=options.get('method','GET'))) as r:return {'status':r.status,'body':r.read().decode()}
  except urllib.error.HTTPError as e:return {'status':e.code,'body':e.read().decode()}
 page.expose_function('backendBridge',bridge)
 html=(root/'index.html').read_text();html=html.replace('<script>', '<script>window.fetch=async (path,opts={})=>{const r=await window.backendBridge(path,opts);return {ok:r.status>=200&&r.status<300,status:r.status,json:async()=>JSON.parse(r.body),text:async()=>r.body}};</script><script>',1)
 page.set_content(html);page.locator('#period').filter(has_text='최신 공통 연도').wait_for();page.screenshot(path=str(root/'documents/screens/01_analysis.png'),full_page=True)
 page.locator('[data-tab=news]').click();page.locator('#evidenceLoad').click();page.locator('#evidenceResult strong').first.wait_for();page.locator('#reviewArticle').click();page.locator('#reviewResult tbody tr').last.wait_for();assert page.locator('#reviewResult tbody tr').count()==30;page.screenshot(path=str(root/'documents/screens/02_news.png'),full_page=True)
 page.locator('[data-tab=living]').click();page.locator('#officialHousehold table').wait_for();assert '1,771,105' in page.locator('#officialHousehold').inner_text();
 for k in ['K','J']:
  for i in range(8):page.locator('#'+k+str(i)).fill('1000' if i==0 else '100')
 assert '70%' in page.locator('#budgetK').inner_text();page.screenshot(path=str(root/'documents/screens/03_living.png'),full_page=True)
 page.locator('[data-tab=policy]').click();page.screenshot(path=str(root/'documents/screens/04_policy.png'),full_page=True)
 page.locator('[data-tab=sources]').click();page.locator('#inventoryLoad').click();page.locator('#inventoryResult').filter(has_text='source_files: 21').wait_for();page.screenshot(path=str(root/'documents/screens/05_sources.png'),full_page=True)
 page.locator('[data-tab=help]').click();page.screenshot(path=str(root/'documents/screens/06_help.png'),full_page=True)
 page.set_viewport_size({'width':1920,'height':1080});page.locator('[data-tab=analysis]').click();assert page.locator('body').evaluate('(e)=>getComputedStyle(e).minWidth')=='1024px';page.screenshot(path=str(root/'documents/screens/07_desktop_1920.png'),full_page=True);assert not errors,errors
 browser.close()
server.shutdown();server.server_close();print('PASS (injected HTTP bridge, not direct browser navigation): desktop six tabs, evidence, 30 rules, household, simulation, inventory, 1920px desktop rendering; no page errors')
