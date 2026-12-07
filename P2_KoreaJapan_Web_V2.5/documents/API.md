# API 명세 — V1.0 실제 구현
기본 주소 http://127.0.0.1:8765. GET 쿼리 `code`는 지표 코드(기본 NY.GDP.PCAP.CD). JSON UTF-8. 통계 DB 읽기 전용. 현재 인증 없음, 개인 PC 전용.

| 메서드 | 경로 | 요청 | 정상 응답 |
|---|---|---|---|
| GET | / | 없음 | HTML |
| GET | /api/catalog | 없음 | groups, missing |
| GET | /api/series | code | rows [{year,KOR,JPN}], metadata,url,code, 선택 restricted/sources |
| GET | /api/article | code | text,policy |
| GET | /api/search | q | WDI INDICATOR_CODE,INDICATOR_NAME 배열 최대 100 |
| GET | /api/csv | code | year,KOR,JPN CSV |
| GET | /api/household | 없음 | year,values,sources,note |
| GET | /api/inventory | 없음 | counts,files |
| GET | /api/evidence | code | id,year,country,value,url,note 배열 |
| GET | /api/journal | 없음 | articles: [], note |
| POST | /api/review | code,text,confirmed | rules,eligible=false,note,hash |
| POST | /api/publish | code,text,confirmed | 검사 결과 + status: HELD |
| POST | /api/ai | code,key,model | text 또는 error; 실제 외부 호출 미검증 |

예시 PowerShell: `Invoke-RestMethod 'http://127.0.0.1:8765/api/series?code=NY.GDP.PCAP.CD'`.
POST 예시: `Invoke-RestMethod -Uri 'http://127.0.0.1:8765/api/review' -Method Post -ContentType 'application/json' -Body (@{code='NY.GDP.PCAP.CD';text='검증용 합성 본문';confirmed=$false} | ConvertTo-Json)`.
알 수 없는 경로 404, POST 입력 오류 400. 미등록 코드 조회는 결측 배열 반환(오류 코드 정책 후속 개선). 요청 제한/인증/CSRF 방어는 배포 전 개선 필요.

### GET /api/rows (V1.4)
`table=household_kr&q=소비지출&from=2019&to=2025&offset=0` → `{total, columns, rows}`. 허용 테이블 5종(국제통계, 추가통계, 한국·일본 가계, 한국 주거). 100행 단위, 입력 기간 필터 및 검색어 파라미터 적용. 범위 역전/허용되지 않은 테이블은 400.

## V2.0 추가 API (기본 포트 8876)
POST /api/agent: JSON {question, mode, prior, model, key}. mode는 guided(규칙 기반 실제 데이터 조회), agent(실 모델 도구 호출). 응답 {mode,answer,trace,prompt_version,approval,note}; 오류 400. approval은 HELD. 키는 저장하지 않는다. GET /api/agent/evaluate: {total,passed,cases,method}. 기존 API는 유지. GET /data/raw/<파일>.pdf: 보관된 공식 보고서 읽기. 자세한 처리 및 권한은 P2_1202_수업적용_개발명세_V2.0.md 참조.


## V2.1 추가 API
GET `/api/stat?code=NY.GNP.PCAP.CD&from=2016&to=2025&method=summary&country=KOR`
지원: quality, summary, histogram, timeseries, correlation, regression, group_summary. 응답: raw, result, insight, source_url, source_note, source, engine, start, end, country, code. 입력/조건 오류 400. DB 읽기 전용.
AI 도구: analyze_statistics(code,start_year,end_year,method,country). 실제 모델 미검증, 모의 호출 검증.
