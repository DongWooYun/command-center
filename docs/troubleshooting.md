# 트러블슈팅

| 증상 | 원인 | 해결 |
|---|---|---|
| `expected token to be a str, received NoneType` | `.env`를 못 읽음(파일명 `.env.txt`, 위치 오류, 변수명 오타, 저장 안 함) | 파일명이 정확히 `.env`인지, 항목이 `DISCORD_TOKEN=`인지 확인 후 저장 |
| 토큰 오류(LoginFailure) | 퍼블릭 키 등 엉뚱한 값을 넣음 | 봇 메뉴 -> Reset Token으로 받은 토큰(점 `.` 두 개가 있는 약 70자) 사용 |
| Message Content Intent를 못 찾음 | 일반 정보가 아닌 `봇` 메뉴에 있음 | 봇 메뉴 -> 아래로 스크롤 -> Privileged Gateway Intents -> 켜고 저장 |
| 봇은 온라인인데 명령 무반응 | Message Content Intent 꺼짐 / 채널 접근 권한 / 비공개 채널 | 인텐트 저장 여부, 채널 권한 확인 |
| 인터랙션 엔드포인트 URL 오류 | 예시 주소가 입력됨 | 그 칸은 비워 둔다 |
| `python`을 인식 못함 | Python 설치 시 PATH 체크 누락 | 재설치(Add Python to PATH) 또는 전체 경로로 실행 |
| 답이 두 번 옴 | 같은 토큰으로 두 곳에서 실행 중 | 한 곳만 남기고 종료, 개발용 토큰 분리 |
| 모듈 없음(ModuleNotFoundError) | 다른 파이썬에 설치함 | 같은 터미널에서 `pip install -r requirements.txt` |
