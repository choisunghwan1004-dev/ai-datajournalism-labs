# P2 Korea–Japan V2.5 web deployment launcher
2026-12-07. V2.4 애플리케이션용 웹 실행 파일입니다. 전체 실행 패키지와 실제 DB는 별도 전달하며 이 디렉터리만 복제해서는 실행할 수 없습니다. 기존 프로그램 소스, SHAI 내부 엔진, 원본 데이터, 인증정보는 여기에서 공개하지 않습니다.

## 실행
전체 V2.5 ZIP을 압축 해제하고 Windows에서 START_WEB.bat를 실행합니다. Linux VM에서는 Python 3.11/3.12와 venv를 준비하고 bash START_WEB.sh를 실행합니다. 기존 V2.4 프로그램의 UI와 API를 그대로 호출합니다. 127.0.0.1:8877에서만 수신합니다.
원격 시연: SSH 포트 포워딩으로 8877에 접속합니다. 공개 운영은 HTTPS 역방향 프록시, WEB_PUBLIC_HOST, WEB_USER, WEB_PASSWORD(16자 이상), 별도 보안 설정이 필요합니다. 포트 8877 및 8190을 인터넷에 직접 개방하지 않습니다.
SHAI MCP/HTTP 연결은 전체 ZIP의 MCP_SETUP_KO.md와 WEB_SETUP_KO.md를 참조합니다. RC4 호환 패치는 복사본 테스트를 통과했지만 실제 로컬 모델 및 원격 통신은 미검증입니다.
기존 30개 테스트와 신규 웹 테스트 5개 통과. 모델은 모의 응답, DB는 실제 자료입니다. Windows 신규 실행 파일 및 실클라우드 배포 미검증. 기존 승인 보류 상태 유지.

## 3차 과제 시각화 V1.1

결과 처리, 시연 순서, 검증 범위는 [3차 결과 안내](P3_RESULTS_KO.md)를 참조하세요. Windows 시연은 전체 실행 ZIP의 START_P2.bat에서 시작합니다.
