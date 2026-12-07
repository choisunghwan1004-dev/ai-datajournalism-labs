# V2.4 MCP 연결 시험판 (2026-12-04)
기준: V2.3 연결 시험판 및 Drive RC2 실제 원본. 기존 V2.2 원본 미확보 상태는 동일.
- 기존 RC2 `mcp_connection.py`의 run() 재사용, stdio 전송. 원본 엔진은 배포하지 않음.
- 기존 서버에 p2_news_chat 도구 추가. 모델 호출은 기존 V2.3의 로컬 모델 어댑터 사용. P2 실제 DB/통계 도구는 기존 하네스에서 실행. 외부 OpenAI API 없음.
- MCP 기본, HTTP는 명시적으로 SHAI_P2_TRANSPORT=http 설정 시만 사용. 연결 실패 시 자동 우회하지 않음.

## Windows 설정
1. 기존 SHAI RC2 engine 폴더의 백업 또는 작업 복사본에서 `python shai_patch/install_mcp_patch.py "C:\실제\engine"` 실행. 원본 해시가 다르면 중단한다. mcp_server.py.p2-original 백업 생성. 기존 p2_news_chat.py가 동일하면 유지. 이 작업은 사용자가 직접 수행해야 한다.
2. 기존 SHAI Python 환경에 원본 requirements-mcp.txt의 MCP SDK 설치 여부 확인. 설치된 Ollama 모델 이름은 `ollama list`에서 확인. 모델 자동 다운로드 없음. SHAI_PYTHON 환경변수에 실제 SDK 설치 Python exe 절대 경로를 설정할 수 있다.
3. START_SHAI_MCP.bat 실행, engine 경로·workspace 경로·설치 모델명 입력. 실제 MCP 도구 목록에서 p2_news_chat 발견 시에만 프로그램 실행. 독립 분석은 START.bat 사용.
4. AI Agent의 SHAI 로컬 모드에서 2025년 GNI 비교 질문. 실제 모델 호출 결과는 기자 검토 전 초안. 승인 상태 HELD 유지.
5. 복구: MCP 서버 중지 후 mcp_server.py.p2-original을 원본으로 복원. HTTP 패치에서 공유하는 p2_news_chat.py는 임의 삭제하지 않는다.

## 검증 범위
- 기존 서버 9, Agent 7, 통계 5, V2.3 SHAI 서비스 5, 신규 MCP 연결 3, 원본 RC2 MCP 클라이언트 4: 33/33 자동 테스트 통과. 신규 MCP 테스트는 실제 원본 client와 모의 SDK, 실제 통계 DB 사용. SDK 및 로컬 모델 실통신 미검증. 현 환경 MCP SDK 없음. 원격 SHAI 브리지 ping 429.
- 본 버전은 원본 MCP stdio 경로를 구현했지만 Windows 설치 및 실제 MCP 통신 완료를 의미하지 않는다. 기존 V2.2 기능 복원, 실제 BERT 학습 등은 별도 남음.
