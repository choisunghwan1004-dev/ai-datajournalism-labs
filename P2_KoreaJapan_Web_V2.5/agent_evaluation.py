"""Fixed expected values independently read from DB before coding (rounded tolerance)."""
CASES=[
('2020년 1인당 GNI 비교','NY.GNP.PCAP.CD',2020,35000,41880),('2025년 1인당 GNI 비교','NY.GNP.PCAP.CD',2025,37880,38340),
('2020년 1인당 GDP 비교','NY.GDP.PCAP.CD',2020,33645.771955,41098.973900),('2025년 1인당 GDP 비교','NY.GDP.PCAP.CD',2025,36226.966364,35951.044955),
('2020년 출산율 비교','SP.DYN.TFRT.IN',2020,.837,1.33),('2025년 출산율 비교','SP.DYN.TFRT.IN',2025,None,None),
('2020년 기대수명 비교','SP.DYN.LE00.IN',2020,83.426829,84.56),('2025년 기대수명 비교','SP.DYN.LE00.IN',2025,None,None),
('2020년 총인구 비교','SP.POP.TOTL',2020,51836239,126261000),('2025년 총인구 비교','SP.POP.TOTL',2025,51684564,123366734),
('2020년 물가상승률 비교','FP.CPI.TOTL.ZG',2020,.537288,-.024996),('2025년 물가상승률 비교','FP.CPI.TOTL.ZG',2025,2.123094,3.172530),
('2020년 실업률 비교','SL.UEM.TOTL.ZS',2020,3.931,2.809),('2025년 실업률 비교','SL.UEM.TOTL.ZS',2025,2.683,2.451),
('2020년 고령화율 비교','SP.POP.65UP.TO.ZS',2020,15.822166,28.918174),('2025년 고령화율 비교','SP.POP.65UP.TO.ZS',2025,20.330419,29.994097),
('2020년 인터넷 이용률 비교','IT.NET.USER.ZS',2020,96.505061,90.219458),('2025년 인터넷 이용률 비교','IT.NET.USER.ZS',2025,None,None),
('2020년 경제성장률 비교','NY.GDP.MKTP.KD.ZG',2020,-.700242,-4.283279),('2025년 경제성장률 비교','NY.GDP.MKTP.KD.ZG',2025,1.007018,1.193113)]
def evaluate(h):
 rows=[]
 for q,code,year,k,j in CASES:
  try:
   d=h.guided(q); t=next(x['result'] for x in d['trace'] if x['tool']=='compare_statistics'); r=t['rows'][0]
   def eq(a,b):return a is None if b is None else a is not None and abs(a-b)<.0001
   ok=t['indicator']['code']==code and r['year']==year and eq(r['KOR'],k) and eq(r['JPN'],j) and ((k is not None and j is not None) or '확인 불가' in d['answer'])
   rows.append({'question':q,'expected':[code,year,k,j],'actual':[t['indicator']['code'],r['year'],r['KOR'],r['JPN']],'pass':ok})
  except Exception as e:rows.append({'question':q,'pass':False,'error':str(e)})
 return {'total':len(rows),'passed':sum(r['pass'] for r in rows),'cases':rows,'method':'고정 기대값 비교; 모델 및 RAGAS 미실행'}
