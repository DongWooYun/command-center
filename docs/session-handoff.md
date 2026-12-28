# 사령탑1 (command-center) 세션 인계서 (2026-12-28)

## 1. 작업 규칙 및 보안 수칙 (필수 준수)
- **비밀 정보 금지:** `.env`, `DISCORD_TOKEN`, `GEMINI_API_KEY`, `NOTION_TOKEN`, `NOTION_WORK_LOG_DB_ID` 실제 값을 요청·출력·커밋·문서에 절대 남기지 말 것.
- **아키텍처 원칙 (`CLAUDE.md`, `docs/architecture.md`):**
  - 봇 코드는 `bot/` 아래에 유지하고, 모델별 어댑터(`bot/adapters/`)를 분리하며, 봇 본체는 `ask_model(name, system, prompt)`(`bot/llm_router.py`) 단일 진입점만 호출할 것.
  - 비동기/스레드 처리 + 타임아웃 + 예외 발생 시 `#오류-로그` 전송 원칙을 지킬 것.
- **정리·변경 원칙:** 파일 및 Notion 항목은 삭제 대신 `보관함` 이동을 원칙으로 하며, 변경 전 설명 후 작은 단위로 하나씩 진행할 것.
- **문서 갱신 원칙:** 단계 완료 시 기준 문서인 `docs/roadmap.md`와 `docs/session-handoff.md`를 먼저 갱신한 뒤 사본(`docs/wbs-shared.md` 등)을 맞출 것.

## 2. 현재 완료된 지점 (2026-12-28 KST 기준)
- **Step 1 완료:** Discord `!ping` 응답 확인.
- **Step 1.5 (GitHub 업로드·동기화) 완료:** 개인 장비 로컬 환경(`C:\Users\WASSET\Desktop\command-center`)과 GitHub `main` 동기화 완료. 현재 작업 환경은 현실적 여건상 당분간 개인 PC급으로 간주하고 설계·개발을 진행하며, 세부 체크리스트는 `docs/roadmap.md`를 기준으로 확인.
- **Step 2-A 완료:**
  - `bot/adapters/gemini_adapter.py`, `bot/llm_router.py`, `bot/bot.py`, `requirements.txt` 구현 및 `main` 반영 완료.
  - Discord `#명령`에서 `!질문` 실행 시 Gemini API `503 UNAVAILABLE` 예외가 포착되어 `#오류-로그` 채널로 정상 전송됨을 확인(외부 서버 일시 과부하, 예외 알림 흐름 정상 동작).
- **Step 2-A 후속 완료 (M2, 2026-12-28):**
  - `gemini-3.8-flash`에서 `503`이 다시 발생해 `bot/adapters/gemini_adapter.py`에 재시도·예비 모델 전환을 추가. 일시 장애(500/502/503/504)는 2초 뒤 1회 재시도 후 `gemini-3.5-flash-lite`로 전환, 한도 초과(429)와 시간 초과(호출당 30초)는 바로 예비 모델로 전환, 잘못된 키 등 그 외 오류는 바로 `#오류-로그`로 전송.
  - 재시도나 예비 모델로 답한 경우 콘솔에 `[gemini] 실패 N회 후 ... 모델로 응답했습니다.` 출력. `ask_model` 단일 진입점은 변경 없음.
  - Discord `#명령`에서 `!질문` 정상 답변 확인.
- **Step 2-B 1차 완료 (Notion 통합 및 `작업 로그` DB 연동 확인):**
  - Notion 개발자 연결 `command-center` 통합 생성 및 `.env`에 `NOTION_TOKEN`, `NOTION_WORK_LOG_DB_ID` 등록 완료(`.gitignore`로 `.env` 제외 확인).
  - `scripts/add_work_log_props.py` 실행으로 Notion `작업 로그` DB에 `시각`, `구분`, `단계`, `완료 지점`, `참조 파일`, `다음 할 일` 속성 추가 완료.
  - `scripts/add_test_work_log.py` 실행으로 `작업 로그` DB에 테스트 로그 1건(`Step 2-B 작업 로그 DB 연결 테스트`) 정상 생성 및 표 반영 확인.
- **Step 2-B 2차 완료 (작업 로그 공용 기록 모듈):**
  - `scripts/work_log.py` 구현: 공통 함수 `_write_log`와 공개 함수 `log_start` / `log_end` / `log_error`. `requests`로 Notion API(`Notion-Version: 2022-06-28`)를 직접 호출하며, 토큰·DB ID는 `.env`에서만 읽고 출력 시 마스킹. 기록 실패 시 예외를 던지지 않고 `False`를 반환(본 작업을 막지 않음).
  - `log_error`는 별도 오류 속성 없이 `구분=오류`, `완료 지점`에 `오류: ...` 형태로 기록.
  - 테스트 호출로 `START` / `END` / `오류` 구분 행이 `작업 로그` DB에 정상 기록되는 것 확인(테스트 행은 삭제하지 말고 `보관함` 이동 또는 `[테스트]` 표기로 구분).
  - `requirements.txt`에 `requests`를 명시(기존에는 `google-genai`의 하위 의존성으로만 설치되어 있었음).
  - Notion `작업 로그` DB의 기본 `날짜` 열은 코드에서 쓰지 않으므로 삭제 대신 숨김 처리.
  - 일회성 `scripts/add_test_work_log.py`는 `work_log.py`로 대체되어 삭제하지 않고 `보관함/scripts/`로 이동(`git mv`).
- **Step 2-B 3차 완료 (봇 오류 → Notion 자동 기록):**
  - `bot/bot.py`의 `send_error_log()`가 콘솔·`#오류-로그`에 더해 Notion `작업 로그`에도 `log_error`로 기록. 동기 함수라 `asyncio.to_thread` + `create_task`로 백그라운드 실행(타임아웃 20초)하여 Discord 응답을 지연시키지 않음.
  - 기록 모듈 import 실패나 기록 실패 시에도 봇은 정상 동작(경고만 출력). Notion에 남기는 문자열에서 `DISCORD_TOKEN`, `GEMINI_API_KEY` 값을 `***`로 마스킹. `단계`는 `기타`, 이름은 `<명령> 오류` 형식, 참조 파일은 `bot/bot.py`.
  - 검증: 잘못된 `GEMINI_API_KEY`로 `!질문`을 실행해 `400 INVALID_ARGUMENT` 오류가 `#오류-로그`와 Notion `작업 로그` 양쪽에 기록되는 것 확인(`어댑터 분리`, `ask_model` 단일 진입점은 변경 없음).
- **Step 2-B 4차 완료 (START/END/오류 기록 도구):**
  - `scripts/step_log.py` 구현: `start`(시작), `end`(종료), `run`(명령 실행 전후로 START와 END 또는 오류를 자동 기록). 저장소 루트에서 `python scripts/step_log.py run --step "기타" -- <명령>` 형태로 실행.
  - `run`에서 명령이 실패하면 `log_error` 인자 이름 불일치(`error_msg` → `error`)로 멈추던 버그 수정. 일부러 실패시킨 명령이 `구분=오류`로 Notion에 기록되는 것 확인(2026-12-28).
  - **주의:** `run`은 실행한 명령 전체를 Notion에 기록하므로, 토큰·키가 들어간 명령에는 사용하지 말 것.
- **Step 2-B 5차 완료 (외부 AI 세션 기록, 2026-12-28):**
  - `bot/external_session.py`: `!외부 AI이름 주제 | 이유` → `START`, `!복귀 결론 | 참조 파일 | 다음 할 일` → `END`. `|` 뒤는 생략 가능하며 `단계`는 `기타`로 기록.
  - 한 번에 한 세션만 진행. 진행 중인 세션은 `data/external_session.json`(Git 제외)에 저장되어 봇을 재시작해도 유지. Notion 기록에 실패하면 세션 상태를 바꾸지 않음.
  - Discord에서 `!외부`·`!복귀`를 실행해 Notion에 기록되는 것 확인.
- **봇 실행·오류 경로 테스트:** `start_bot.bat` 더블클릭 또는 저장소 루트에서 `python -m bot.bot`으로 실행(창을 닫으면 봇도 종료, 동시에 두 개 실행 금지). 오류 경로 테스트는 같은 PowerShell 창에서 `$env:GEMINI_API_KEY = "invalid-test-key"`를 지정한 뒤 실행(`.env` 수정 불필요, 창을 닫으면 해제). 기록 직후 바로 종료하면 백그라운드 기록이 끊길 수 있으니 10초 정도 기다린 뒤 종료.
- **주의 (환경):** Windows PowerShell 5.1에서 `type` 등으로 한글 UTF-8 파일을 열면 글자가 깨져 보일 수 있음(표시 문제). 파일은 UTF-8로 저장하고, 확인은 `Get-Content <파일> -Encoding UTF8` 사용.

## 3. 새 AI가 먼저 확인해야 할 핵심 파일
1. `CLAUDE.md` — 협업 및 코드·문서 작성 규칙
2. `docs/roadmap.md` & `docs/session-handoff.md` — 전체 로드맵 체크 상태 및 인계 기준 문서
3. `docs/architecture.md` & `docs/security.md` — 어댑터/라우터 구조 및 보안·데이터 민감도 등급 규칙
4. `bot/bot.py`, `bot/llm_router.py`, `bot/adapters/gemini_adapter.py` — 현재 Discord 봇 및 Gemini 연동 구현체 (`bot/bot.py`의 `send_error_log`는 Notion 작업 로그에도 기록)
   - `bot/external_session.py` — 외부 AI 세션 기록 명령(`!외부` / `!복귀`)
5. `scripts/work_log.py` — 작업 로그 공용 기록 모듈(`log_start` / `log_end` / `log_error`)
6. `scripts/step_log.py` — START/END/오류 기록 명령줄 도구(`start` / `end` / `run`)
7. `scripts/add_work_log_props.py` — Notion `작업 로그` DB 스키마 설정 스크립트 (일회성 테스트 스크립트 `add_test_work_log.py`는 `보관함/scripts/`로 이동됨)

## 4. 다음 할 일 (1순위부터 순서대로)
1. **Git 반영 확인:** `bot/bot.py`, `bot/external_session.py`, `start_bot.bat`, `docs/roadmap.md`, `docs/session-handoff.md` 커밋·푸시 후 `main` 동기화 확인.
2. **M3 마무리 (정제 아카이브):** 파일 중심 흐름 추적 + 별도 입력 원시데이터 정제 아카이브(AI 초안 → 사람 확인·확정 반자동 구조) 설계부터 설명 후 구현. 업무 데이터는 `docs/security.md` 등급 확정 전까지 외부 모델로 보내지 말 것.
3. **Step 1.5 잔여 항목 점검:** 봇 토큰 Reset·Gemini 키 재발급, 개인 장비 `!ping` 재확인 여부 확인(현재 작업 환경은 당분간 개인 PC급으로 간주).
4. **나머지 Notion DB 및 봇/워크플로우 연결:** `notion/db-schema.md` 기준으로 필요한 후속 DB 연동 및 자동 로그 기록 파이프라인 확장.