# 로드맵 (WBS)

> 최종 업데이트: 2026-12-16
> 원칙: 한 층씩 올린다 / 작은 에이전트 하나를 끝까지 / 삭제 대신 보관 / 큰 작업 전 백업 / 비밀 정보는 공유 금지

## 진행 현황

### Step 1. 사령탑 뼈대 (0 -> 1)
- [x] Discord 서버 `사령탑`, 채널 `명령`, `오류-로그`
- [x] Developer Portal 앱 `사령탑-봇`, Message Content Intent 활성화, 서버 초대
- [x] 봇 실행 및 `!ping` 응답 확인

### Step 1.5. 환경 이전 (회사 PC -> 개인 장비)
- [ ] 회사 PC의 프로젝트 폴더 삭제, 개인 계정 로그아웃
- [ ] Discord 봇 토큰 Reset, Gemini API 키 재발급 (개인 기기에서)
- [x] GitHub 비공개 저장소 생성 후 이 레포 업로드 (로컬 ↔ `main` 동기화 완료)
- [ ] 개인 노트북 또는 Codespaces에서 `!ping` 재확인
- [ ] 개발용 봇(`사령탑-봇-dev`) 별도 생성 (선택)

### Step 2. AI 연결 및 Notion 연동
- [x] 2-A. 봇에 AI 1개(Gemini 우선) 연결: `!질문`, 오류는 `#오류-로그`로 - 완료 (Gemini `503 UNAVAILABLE` 예외가 `#오류-로그`로 전송되는 것 확인)
- [x] 2-B. Notion 새 워크스페이스 연결: 통합 생성, 필요한 페이지만 공유, 작업 로그 DB 1개 연동, 공용 기록 모듈 `scripts/work_log.py`(`log_start`/`log_end`/`log_error`) - 완료
- [x] 2-B 후속(1): 일회성 `scripts/add_test_work_log.py`를 `보관함/scripts/`로 이동 (삭제 대신 보관)
- [x] 2-B 후속(2): 봇 예외 처리에 `log_error` 연결 (`bot/bot.py`의 `send_error_log` → Notion `작업 로그`, 백그라운드 실행) - 잘못된 키로 오류를 유발해 Discord·Notion 동시 기록 확인
- [ ] 2-C. 워크스페이스 구성 (`notion/db-schema.md` 참고)
- [ ] 2-D. AI별 역할 확정, 프롬프트 작성 (`prompts/`)

### Step 3. 라우터 확장
- [ ] 업무별 채널 추가 및 `AGENTS` 설정표 기반 분기
- [ ] 모델을 하나씩 추가 (Gemini -> GPT -> DeepSeek 등)
- [ ] 폴백(실패 시 다음 모델), 호출 로그 기록

### Step 4. 1호 업무 에이전트
- [ ] 반복 업무 1건 선정, 파이프라인 구현 (파일은 Discord 첨부로 받는 방식)
- [ ] 업무 데이터 사용 전 사내 규정 확인 (`docs/security.md`)
- [ ] 정확도 검증

### Step 5. Notion 기존 정보 정리
- [ ] 백업 -> 읽기 전용 분석 -> 규칙 확정 -> 시범 10~20개 -> 전체 (`.claude/skills/notion-cleanup`)

### Step 6. 운영
- [ ] 상시 가동: 클라우드 서버(무료 VM 또는 저가 VPS)에 같은 저장소를 받아 실행
- [ ] 사용량·비용 모니터링, 포트폴리오 정리

## 마일스톤
| 단계 | 완료 기준 | 상태 |
|---|---|---|
| M1 | `!ping` 응답 | 완료 |
| M2 | AI 1개로 `!질문` 답변 | 대기 (Gemini 정상 응답 확인 필요, 503 해소 후) |
| M3 | Notion 작업 로그 자동 기록 | 진행 중 (오류 자동 기록 완료, START/END 기록 자동화 남음) |
| M4 | 채널별 모델·프롬프트 분기 | 대기 |
| M5 | 1호 업무 에이전트 실제 업무 1건 처리 | 대기 |
| M6 | 기존 Notion 정리 완료 | 대기 |
| M7 | 클라우드 상시 가동 | 대기 |
