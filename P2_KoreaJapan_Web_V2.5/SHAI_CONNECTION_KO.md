# V2.3 연결 시험판 — 2026-12-04
기준: 확보한 V2.1 ZIP + Drive SHAI TOTAL MANAGEMENT PATCH 08 RC2 원본. V2.2 원본은 현재 환경에서 미확보. V2.2 보고된 기능을 복원했다고 주장하지 않는다. 기존 V2.1 기사 승인은 보류 방식이다.

## 실행
1. 전체 ZIP을 별도 폴더에 풀고 START.bat 실행. 기존 통계 분석은 INSTALL_STAT_DEPENDENCIES.bat의 의존성이 필요하다. 독립 자료 조회는 SHAI 없이 가능.
2. SHAI RC2 원본의 engine 폴더(실제 gateway.py 및 adapters.py 존재)를 확인. 기존 작업 복사본에서 `python shai_patch/install_patch.py "C:\실제경로\engine"` 실행. 실제 경로로 바꾼다. 정확한 RC2 gateway 해시가 다르면 수정하지 않는다. 원본 백업 gateway.py.p2-original을 생성한다. 기존 SHAI 코드 원본은 과제 ZIP에 넣지 않았다.
3. 기존 SHAI 로컬 HTTP 서버 실행 환경에 기존 REA_ENGINE_TOKEN(24자 이상), SHAI_P2_MODEL(실제 설치된 Ollama 모델 이름)을 설정. Ollama 주소 기본 http://127.0.0.1:11434. `ollama list`로 모델 이름 확인. 자동 다운로드 없음. 기존 server.py 실행 계약: `python server.py --workspace "실제 작업 폴더" --port 8190`. 기존 서버와 중복 실행하지 않는다. 패치 후 재시작 필요.
4. P2 실행 환경에도 동일한 REA_ENGINE_TOKEN을 설정. 다른 로컬 포트 사용 시 SHAI_P2_GATEWAY 설정. OpenAI API 키 필요 없음. 서버 측 환경변수만 사용하며 브라우저에서 키를 입력하지 않는다.
5. AI 에이전트 메뉴에서 SHAI 로컬 선택. 2025년 GNI 비교 입력. 모델이 선택한 허용 도구로 실제 DB를 읽고 최대 5회 호출. 답변은 항상 승인 보류 초안. 근거 존재 확인은 답변 전체의 사실 검증을 뜻하지 않는다.
6. 연결 실패는 SHAI_ERROR로 표시. 독립 자료 조회로 전환. 복원: SHAI 서버 정지, gateway.py.p2-original을 gateway.py로 복원하고 p2_news_chat.py를 제거한 뒤 재시작.

## 시험 결과
- 기존 서버 9, Agent 7(기존 모의 모델 포함), 통계 5, 신규 SHAI 5, HTTP 통합 1: 27/27 PASS.
- 실제 RC2 HTTP 서버 + 실제 P2 HTTP 서버 + 실제 DB + 모의 Ollama 모델. 인증 없는 요청 401, 2025 GNI 한국 37880 일본 38340 확인. 실제 모델 추론 및 MCP 전송 자체는 미검증(이번 경로는 기존 인증 HTTP 게이트웨이). Windows 실기 및 브라우저 화면은 미검증. DB 연결 종료 관련 ResourceWarning 존재.
- V2.2 원본, 실제 BERT/Fine-tuning/QLoRA/RAGAS, 기사 최종 승인 및 최신 배포는 남음. 기존 평가 및 통계 기능 유지. 새로운 평가 모델 설치 없음.
- 기존 README/API 문서는 이전 버전의 기록으로 보존. 이 파일이 연결 시험판 실행 안내에 우선한다.
