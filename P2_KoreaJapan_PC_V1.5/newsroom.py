import sqlite3, hashlib, json, datetime

def household(c):
    kr=dict(c.execute("select item,value from household_kr where household='1인' and period='2025' and group_name='전체가구'"))
    jp=dict(c.execute("select item,value from household_jp where group_name='all' and row_no between 58 and 150"))
    kt,jt=kr['소비지출'],jp['消費支出']
    pairs={'total':(kt,jt),'food':(kr['01.식료품 · 비주류음료'],jp['食料']),'housing':(kr['04.주거 · 수도 · 광열'],jp['住居']+jp['光熱・水道']),'medical':(kr['06.보건'],jp['保健医療']),'transport_communication':(kr['07.교통 · 운송']+kr['08.정보통신'],jp['交通・通信'])}
    return {'year':2025,'budget':{'KOR':[None,kr['04.주거 · 수도 · 광열'],kr['01.식료품 · 비주류음료'],kr['07.교통 · 운송'],kr['08.정보통신'],0,kr['06.보건'],kt-sum([kr['04.주거 · 수도 · 광열'],kr['01.식료품 · 비주류음료'],kr['07.교통 · 운송'],kr['08.정보통신'],kr['06.보건']])],'JPN':[None,jp['住居'],jp['食料'],jp['交通・通信']-jp['通信'],jp['通信'],jp['光熱・水道'],jp['保健医療'],jt-sum([jp['住居'],jp['食料'],jp['交通・通信'],jp['光熱・水道'],jp['保健医療']])]},'values':{k:{'KOR':a,'JPN':b,'KOR_share':round(a/kt*100,3),'JPN_share':round(b/jt*100,3)} for k,(a,b) in pairs.items()},'sources':['KOSIS: '+c.execute('select filename from source_files where source_id=1').fetchone()[0],'https://www.stat.go.jp/english/data/tanshin/2025n/zuhyou/vt01.xlsx'],'note':'2025년 1인 전체 가구 월평균. 원/엔 직접 비교 금지. 소비지출 비중은 참고용이며 식료품·주거 등 분류 및 표본 차이가 있어 단정 금지. 소득 결측.'}

def inventory(c):
    tables=['observations','supplemental_observations','household_kr','household_jp','housing_kr','source_files','workbook_cells']
    return {'counts':{t:c.execute('select count(*) from '+t).fetchone()[0] for t in tables},'files':[dict(r) for r in c.execute('select * from source_files')]}

def evidence(s):
    return [{'id':f'{s["code"]}:{r["year"]}:{k}','year':r['year'],'country':k,'value':r[k],'url':s['url'],'note':s['metadata'].get('SOURCE_NOTE','')} for r in s['rows'] for k in ('KOR','JPN') if r[k] is not None]

RULES=['지표 코드','한국 자료','일본 자료','공통 연도','비교 가능성','출처 URL','근거 식별자','기사 본문','원본 초안 일치','공통 기준연도','한국 수치','일본 수치','단위','증감 계산','반올림','결측 표시','조사 대상','국가 구분','통화 구분','구매력 기준','표본 차이','인과관계','정책 효과','인용 정확성','최신성','편향 표현','AI 표시','권리 확인','BERT 보조 분석','사람 원본 확인']
def review(s,p,original):
    text=p.get('text',''); both=[r for r in s['rows'] if r['KOR'] is not None and r['JPN'] is not None]; ev=evidence(s)
    exact=text==original and bool(both) and not s.get('restricted'); checks={0:bool(s['metadata']),1:any(r['KOR'] is not None for r in s['rows']),2:any(r['JPN'] is not None for r in s['rows']),3:bool(both),4:not s.get('restricted'),5:s['url'] in text,6:bool(ev),7:bool(text.strip()),8:exact,26:'초안' in text or 'AI' in text,29:p.get('confirmed') is True}
    # Rules not mechanically established remain review-required, never fabricated PASS.
    rows=[{'id':i+1,'rule':n,'status':('PASS' if checks[i] else 'FAIL') if i in checks else 'REVIEW_REQUIRED'} for i,n in enumerate(RULES)]
    return {'rules':rows,'eligible':False,'note':'자동 검증은 일부만 구현. 미검증 규칙 및 BERT가 남아 최종 승인 차단.','hash':hashlib.sha256(text.encode()).hexdigest()}
def publish(root,p,result):
    db=root/'data'/'editorial.sqlite'; c=sqlite3.connect(db)
    with c:
        c.execute('create table if not exists review_log(id integer primary key, created text, code text, body text, result text, status text)')
        c.execute('insert into review_log(created,code,body,result,status) values(?,?,?,?,?)',(datetime.datetime.now(datetime.timezone.utc).isoformat(),p['code'],p.get('text',''),json.dumps(result,ensure_ascii=False),'HELD'))
    c.close();return {**result,'status':'HELD'}
def journal(root):
    return {'articles':[],'note':'승인 완료 기사 없음. 검증 전 뉴스저널 발행 금지.'}
