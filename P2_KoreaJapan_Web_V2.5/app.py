import sqlite3,json,csv,io,os,webbrowser,threading,urllib.parse,urllib.request,sys,traceback,contextlib
from pathlib import Path
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
ROOT=Path(__file__).resolve().parent
DB=ROOT/'data/Korea_Japan_Integrated_V1.2.sqlite'
GROUPS={
'경제': [('NY.GDP.MKTP.CD','GDP','USD'),('NY.GDP.PCAP.CD','1인당 GDP','USD'),('NY.GDP.PCAP.PP.KD','1인당 GDP 구매력','2021 불변 국제달러'),('NY.GDP.MKTP.KD.ZG','경제성장률','%')],
'소득':[('NY.GNP.PCAP.CD','1인당 GNI (Atlas)','USD'),('NY.GNP.PCAP.PP.KD','1인당 GNI 구매력','2021 불변 국제달러')],
'물가':[('FP.CPI.TOTL.ZG','소비자물가 상승률','%'),('FP.CPI.TOTL','소비자물가지수','2010=100')],
'주거':[], '생활':[('IT.NET.USER.ZS','인터넷 이용률','%'),('IT.CEL.SETS.P2','이동전화 가입','100명당')],
'노동':[('SL.UEM.TOTL.ZS','실업률 (ILO 추정)','%'),('SL.EMP.TOTL.SP.ZS','15세 이상 고용률 (ILO 추정)','%'),('SL.UEM.1524.ZS','청년 실업률 (ILO 추정)','%')],
'의료':[('SP.DYN.LE00.IN','기대수명','년'),('SH.XPD.CHEX.GD.ZS','GDP 대비 경상의료비','%'),('SH.XPD.OOPC.CH.ZS','의료비 본인부담 비중','%')],
'노후':[('SP.POP.DPND.OL','노년부양비','%')],
'인구':[('SP.POP.TOTL','총인구','명'),('SP.DYN.TFRT.IN','합계출산율','명/여성'),('SP.POP.65UP.TO.ZS','65세 이상 인구 비중','%'),('SP.POP.GROW','인구 증가율','%')], '행복':[]}
MISSING={'소득':'평균·최저·실질임금','물가':'식비·외식비·품목 가격','주거':'주택가격·월세·주거비 부담','생활':'교통·통신·공공요금 실제 지출','노동':'연간 근로시간','노후':'연금·노인빈곤율','행복':'삶의 만족도·HDI·여가'}
GROUPS['소득'].append(('OECD_AVG_WAGE_PPP','평균 연간 임금 (구매력)','2025 불변 USD PPP'))
GROUPS['노동'].append(('OECD_HOURS','연간 근로시간 (추세용)','시간/근로자'))
GROUPS['노후'] += [('OLD_POVERTY','노인 상대빈곤율','%'),('NET_PENSION_REPLACEMENT_MODEL','순연금 소득대체율 (모형)','%')]
GROUPS['행복']=[('LIFE_SATISFACTION','삶의 만족도','0–10')]
GROUPS['주거']=[('SINGLE_HOUSING_SHARE','1인 가구 주거·광열 소비 비중','%')]
GROUPS['물가'].append(('SINGLE_FOOD_SHARE','1인 가구 식료품 소비 비중 (정의 차이)','%'))
GROUPS['생활'].append(('SINGLE_MEDICAL_SHARE','1인 가구 보건 소비 비중','%'))
MISSING.update({'소득':'최저임금 및 연간 세후소득','물가':'동일 품목 가격 및 식료품 분류 일치 여부','주거':'동일 주택 월세·주택가격','생활':'세부 항목 정의 일치 여부','노동':'근로시간 국가 간 수준 비교 제한','노후':'빈곤율 조사연도 차이 및 연금 모형값','행복':'조사연도 차이'})
from newsroom import household, evidence, review, publish, journal, inventory

def connect():
 c=sqlite3.connect(DB.resolve().as_uri()+'?mode=ro',uri=True);c.row_factory=sqlite3.Row;return c
def series(code):
 with connect() as c:
  if code.startswith('SINGLE_'):
   h=household(c); key={'SINGLE_HOUSING_SHARE':'housing','SINGLE_FOOD_SHARE':'food','SINGLE_MEDICAL_SHARE':'medical'}.get(code)
   if key:
    a=h['values'][key]; rows=[{'year':y,'KOR':a['KOR_share'] if y==2025 else None,'JPN':a['JPN_share'] if y==2025 else None} for y in range(2016,2026)]
    return {'rows':rows,'metadata':{'INDICATOR_NAME':code,'SOURCE_ORGANIZATION':'KOSIS / Statistics Bureau of Japan','SOURCE_NOTE':h['note']},'url':'https://www.stat.go.jp/english/data/tanshin/2025n/index.html','code':code,'restricted':True,'sources':h['sources']}
  extra=c.execute('select * from supplemental_observations where indicator_code=?',(code,)).fetchall()
  if extra:
   d={y:{'year':y,'KOR':None,'JPN':None} for y in range(2016,2026)}
   for r in extra:
    if r['year'] in d:d[r['year']][r['country_code']]=r['value']
   r=extra[0];return {'rows':sorted(d.values(),key=lambda r:int(r['year'])),'metadata':{'INDICATOR_NAME':code,'SOURCE_ORGANIZATION':'OECD / source ledger','SOURCE_NOTE':r['method_note']},'url':r['source_url'],'code':code,'restricted':code in ('OECD_HOURS','LIFE_SATISFACTION','OLD_POVERTY')}

  rows=c.execute('select year,country_code,value from recent_10_years where indicator_code=? order by year,country_code',(code,)).fetchall(); m=c.execute('select * from indicator_metadata where INDICATOR_CODE=?',(code,)).fetchone()
 d={y:{'year':y,'KOR':None,'JPN':None} for y in range(2016,2026)}
 for r in rows:
  if r['country_code'] in ('KOR','JPN'): d[r['year']][r['country_code']]=r['value']
 return {'rows':sorted(d.values(),key=lambda r:int(r['year'])),'metadata':dict(m) if m else {},'url':'https://data.worldbank.org/indicator/'+code+'?locations=KR-JP','code':code}
def draft(code):
 s=series(code); both=[r for r in s['rows'] if r['KOR'] is not None and r['JPN'] is not None]; label,unit=next(((n,u) for g in GROUPS.values() for k,n,u in g if k==code),(s['metadata'].get('INDICATOR_NAME',code),'원본 단위'))
 if s.get('restricted'):return f'【{label}】\n비교 제한: {s["metadata"]["SOURCE_NOTE"]}\n출처: {s["url"]}\n직접 비교 기사 보류'
 if not both:return '공통 연도 자료 부족: 기사 보류'
 a,b=both[0],both[-1]; f=lambda v:format(v,',.3f').rstrip('0').rstrip('.')
 return f'【{label}로 본 한국과 일본】\n{b["year"]}년 한국은 {f(b["KOR"])} {unit}, 일본은 {f(b["JPN"])} {unit}이다. 같은 연도, 같은 지표로 비교했다.\n{a["year"]}년부터 {b["year"]}년까지 한국의 변화는 {f(b["KOR"]-a["KOR"])} {unit}, 일본의 변화는 {f(b["JPN"]-a["JPN"])} {unit}이다.\n이 지표만으로 국민 생활의 전체 수준이나 정책 효과를 단정할 수 없다.\n자료: {s["metadata"].get("SOURCE_ORGANIZATION", "World Bank WDI")}, {code}\n{s["url"]}\n자동 작성 초안 · 기자 확인 전'
def policy(code):
 return draft(code)+'\n\n[정책 검토 제안 초안]\n1. 관측된 차이와 변화의 원인을 추가 조사한다.\n2. 소득·연령·지역별 영향을 확인하고 양국의 제도 및 비용 자료를 비교한다.\n3. 개선 대안을 검토하되 효과·예산·실행 가능성을 별도 검증한다.\n4. 동일 지표의 추이를 성과 측정 후보로 사용한다.\n정책 효과 및 인과관계는 아직 검증되지 않았다.'
from agent_engine import Harness
AGENT=Harness(series,GROUPS,connect)
class Handler(BaseHTTPRequestHandler):
 def send_data(self,data,typ='application/json; charset=utf-8',status=200):
  if not isinstance(data,bytes):data=(json.dumps(data,ensure_ascii=False) if typ.startswith('application/json') else data).encode('utf-8')
  self.send_response(status);self.send_header('Content-Type',typ);self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store, max-age=0');self.end_headers();self.wfile.write(data)
 def do_GET(self):
  try: self.handle_get()
  except Exception as e:
   traceback.print_exc(); self.send_data({'error':str(e)},status=500)
 def handle_get(self):
  u=urllib.parse.urlparse(self.path);q=urllib.parse.parse_qs(u.query);code=q.get('code',['NY.GDP.PCAP.CD'])[0]
  if u.path=='/':return self.send_data((ROOT/'index.html').read_text(encoding='utf-8'),'text/html; charset=utf-8')
  if u.path.startswith('/data/'):
   target=(ROOT/urllib.parse.unquote(u.path.lstrip('/'))).resolve()
   if (ROOT/'data').resolve() not in target.parents or not target.is_file() or target.suffix.lower() not in ('.js','.csv','.xls','.xlsx','.zip','.pdf'):return self.send_data({'error':'not found'},status=404)
   return self.send_data(target.read_bytes(),'application/javascript; charset=utf-8' if target.suffix=='.js' else ('application/pdf' if target.suffix.lower()=='.pdf' else 'application/octet-stream'))
  if u.path=='/api/health':
   with contextlib.closing(connect()) as c:
    counts=inventory(c)['counts']; actual=c.execute('select count(*) from observations where value is not null').fetchone()[0]
    return self.send_data({'status':'ok','version':'2.3-recovery','counts':counts,'actual_values':actual,'database':DB.name})
  if u.path=='/api/rows':
   tables={'observations':('year','indicator_name || indicator_code || country_code'),'supplemental_observations':('year','indicator_code || country_code'),'household_kr':('substr(period,1,4)','item || household || group_name'),'household_jp':('year','item || group_name'),'housing_kr':('year','item || region || sex')}
   table=q.get('table',['observations'])[0]
   if table not in tables:return self.send_data({'error':'invalid table'},status=400)
   start=int(q.get('from',['2016'])[0]);end=int(q.get('to',['2025'])[0]);offset=max(0,int(q.get('offset',['0'])[0]))
   if start>end:return self.send_data({'error':'시작연도 > 종료연도'},status=400)
   year,term=tables[table];where=f'cast({year} as integer) between ? and ? and ({term}) like ?';args=(start,end,'%'+q.get('q',[''])[0]+'%')
   with contextlib.closing(connect()) as c:
    total=c.execute(f'select count(*) from {table} where {where}',args).fetchone()[0];cur=c.execute(f'select * from {table} where {where} order by cast({year} as integer) asc, rowid asc limit 100 offset ?',(*args,offset));columns=[x[0] for x in cur.description];rows=[dict(r) for r in cur]
   return self.send_data({'total':total,'columns':columns,'rows':rows})
  if u.path=='/api/household':
   with connect() as c:return self.send_data(household(c))
  if u.path=='/api/inventory':
   with connect() as c:return self.send_data(inventory(c))
  if u.path=='/api/evidence':return self.send_data(evidence(series(code)))
  if u.path=='/api/journal':return self.send_data(journal(ROOT))
  if u.path=='/api/agent/evaluate':
   from agent_evaluation import evaluate
   return self.send_data(evaluate(AGENT))
  if u.path=='/api/catalog':return self.send_data({'groups':GROUPS,'missing':MISSING})
  if u.path=='/api/stat':
   try:
    from stat_adapter import run
    return self.send_data(run(series,code,int(q.get('from',['2016'])[0]),int(q.get('to',['2025'])[0]),q.get('method',['summary'])[0],q.get('country',['KOR'])[0]))
   except (ValueError,ImportError) as e:return self.send_data({'error':str(e)},status=400)
  if u.path=='/api/series':return self.send_data(series(code))
  if u.path=='/api/article':return self.send_data({'text':draft(code),'policy':policy(code)})
  if u.path=='/api/search':
   term=q.get('q',[''])[0];
   with connect() as c: rows=c.execute('select INDICATOR_CODE,INDICATOR_NAME from indicator_metadata where INDICATOR_NAME like ? or INDICATOR_CODE like ? limit 100',('%'+term+'%','%'+term+'%')).fetchall()
   return self.send_data([dict(r) for r in rows])
  if u.path=='/api/csv':
   out=io.StringIO(); w=csv.DictWriter(out,fieldnames=['year','KOR','JPN']);w.writeheader();w.writerows(series(code)['rows']);return self.send_data(('\ufeff'+out.getvalue()).encode('utf-8'),'text/csv; charset=utf-8')
  return self.send_data({'error':'not found'},status=404)
 def do_POST(self):
  if self.path=='/api/agent':
   try:
    n=int(self.headers.get('Content-Length','0'))
    if not 0<n<=30000:raise ValueError('요청 크기 오류')
    p=json.loads(self.rfile.read(n)); question=str(p.get('question','')).strip(); prior=str(p.get('prior',''))[:500]
    if not 0<len(question)<=500:raise ValueError('질문은 1~500자')
    mode=p.get('mode','guided')
    if mode not in ('guided','agent'):raise ValueError('지원하지 않는 모드')
    if mode=='agent':return self.send_data(__import__('shai_service').run(AGENT,question,prior))
    return self.send_data(AGENT.guided(question,prior))
   except Exception as e:return self.send_data({'error':str(e)},status=400)
  if self.path in ('/api/review','/api/publish'):
   try:
    p=json.loads(self.rfile.read(min(int(self.headers['Content-Length']),100000))); result=review(series(p['code']),p,draft(p['code']))
    if self.path=='/api/publish':result=publish(ROOT,p,result)
    return self.send_data(result)
   except Exception as e:return self.send_data({'error':str(e)},status=400)
  if self.path!='/api/ai':return self.send_data({'error':'not found'},status=404)
  try:
   p=json.loads(self.rfile.read(min(int(self.headers['Content-Length']),100000)));code=p['code'];data=series(code)
   if data.get('restricted') or not any(r['KOR'] is not None and r['JPN'] is not None for r in data['rows']):raise ValueError('비교 제한 또는 공통 자료 부족')
   from shai_service import run
   d=run(AGENT,code+' 공식 통계 비교 및 탐사기사 초안 작성')
   if d['mode']!='SHAI_DRAFT':return self.send_data({'error':d['answer']},status=503)
   return self.send_data({'text':d['answer']+'\nAI 생성 초안 · 기자 최종 검증 전'})
  except Exception as e:self.send_data({'error':str(e)},status=400)
if __name__=='__main__':
 try:
  if not DB.is_file():raise FileNotFoundError(f'Database missing: {DB}. Extract the entire ZIP before running START.bat.')
  with contextlib.closing(connect()) as c:
   counts=inventory(c)['counts']; print('Database OK:',DB.name,counts,flush=True)
  host='127.0.0.1';port=int(os.environ.get('PORT','8877'))
  try:server=ThreadingHTTPServer((host,port),Handler)
  except OSError:
   print('Requested port unavailable; selecting a free local port.',flush=True);server=ThreadingHTTPServer((host,0),Handler)
  url=f'http://{host}:{server.server_port}/';print('OPEN:',url,flush=True)
  if '--no-browser' not in sys.argv:threading.Timer(0.5,lambda:webbrowser.open(url)).start()
  try:server.serve_forever()
  except KeyboardInterrupt:pass
  finally:server.server_close()
 except Exception:
  traceback.print_exc();sys.exit(1)
