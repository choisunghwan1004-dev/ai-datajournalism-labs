"""Bridge from authoritative local SQLite series to unchanged Workbench V1.5 functions."""
METHODS={'quality':'자료 품질','summary':'기술통계','histogram':'도수분포','timeseries':'시계열','correlation':'상관분석','regression':'회귀분석','group_summary':'국가별 기술통계'}
def run(series,code,start,end,method,country='KOR'):
    import pandas as pd
    from stat_workbench.engine import analyze
    from stat_workbench.insight_engine import build_insight_report
    if method not in METHODS: raise ValueError('연간 집계자료에 허용되지 않는 기법')
    if country not in ('KOR','JPN'): raise ValueError('국가 선택 오류')
    if not 2016<=start<=end<=2025: raise ValueError('2016~2025 연도 범위 확인')
    s=series(code)
    if not s['metadata']: raise ValueError('등록된 지표가 아닙니다')
    if s.get('restricted') and method not in ('quality','summary','histogram','timeseries'): raise ValueError('국가 간 직접 비교 제한 지표')
    raw=[r for r in s['rows'] if start<=r['year']<=end]
    df=pd.DataFrame(raw); df['date']=pd.to_datetime(df['year'].astype(str)+'-01-01'); opts={'x':country,'bins':5,'date':'date','frequency':'MS','window':2,'aggregation':'mean'}
    if method in ('correlation','regression'):
        opts={'x':'KOR','y':'JPN'}
        if df[['KOR','JPN']].dropna().shape[0]<3:raise ValueError('동일 연도 유효 관측 쌍 3개 이상 필요')
    if method=='group_summary':
        df=df.melt(id_vars=['year'],value_vars=['KOR','JPN'],var_name='country',value_name='value');opts={'x':'value','group':'country','aggregation':'mean'}
    if method=='timeseries':
        if df[country].notna().sum()<2:raise ValueError('유효 연도 2개 이상 필요')
        # Annual observations are not monthly series: use original daily grouping on Jan 1,
        # retain only observed dates (mean aggregation); moving average is over observed years.
        opts['frequency']='D'
    result=analyze(df,method,opts,missing='drop'); insight=build_insight_report(result,df,opts,missing='drop')
    result['warnings'].append('연간 집계자료의 탐색적 분석이며 인과관계나 독립 표본 추론을 의미하지 않습니다.')
    if method=='timeseries':result['warnings'].append('연도별 대표 날짜 1월 1일 사용. 이동평균은 관측 연도 기준이며 결측 연도는 제외합니다.')
    return {'code':code,'source_url':s['url'],'source_note':s['metadata'].get('SOURCE_NOTE',''),'source':'SQLite','start':start,'end':end,'country':country,'raw':raw,'result':result,'insight':insight,'engine':'STAT WORKBENCH V1.5'}
