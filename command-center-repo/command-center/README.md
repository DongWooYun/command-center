# 사령탑1 (command-center)

Discord를 명령·알림 창구(사령탑)로, Notion을 기록 창고로, 여러 AI 모델을 두뇌로 연결하는 **개인용 AI 에이전트 환경**입니다.

> 현재 상태: Step 1 완료 (봇이 `!ping`에 응답). 다음 작업은 Step 2-A (봇에 AI 1개 연결).
> 로드맵: `docs/roadmap.md` / 새 대화 세션에서 이어가기: `docs/session-handoff.md`

## 구조

```
[Discord 서버 "사령탑"]  명령 입력 / 결과 알림 (모바일 앱으로도 사용)
        |
[Python 봇 "사령탑-봇"]  명령 수신 -> 라우팅 -> AI API 호출
        |
[AI 모델들]  Gemini / GPT / DeepSeek / Claude(API) ...
        |
[Notion 워크스페이스]  작업 로그 · 지식 DB · 학습 로그
```

## 폴더

| 경로 | 내용 |
|---|---|
| `bot/` | 봇 코드 |
| `docs/` | 로드맵, 아키텍처, 보안, 트러블슈팅, 결정 기록, 세션 인계 |
| `prompts/` | 역할별 프롬프트 템플릿과 에이전트 프롬프트 |
| `notion/` | Notion DB 설계와 정리 규칙 |
| `.claude/skills/` | 프로젝트용 스킬 (점검, 정리 규칙, 프롬프트 작성 등) |
| `samples/` | 가상(연습용) 데이터만 |
| `.devcontainer/` | GitHub Codespaces 환경 설정 |

## 빠른 시작

### 개인 노트북 (Windows 기준)

```
git clone https://github.com/<내아이디>/command-center.git
cd command-center
pip install -r requirements.txt
copy .env.example .env      # 그다음 .env에 토큰 입력 (Mac/Linux: cp)
python bot/bot.py
```

### GitHub Codespaces

1. 저장소에서 Code -> Codespaces -> Create codespace on main
2. GitHub 설정의 Codespaces secrets에 `DISCORD_TOKEN` 등을 등록 (환경변수로 전달됨)
3. 터미널에서 `python bot/bot.py`

## 보안 원칙

- 토큰·API 키는 `.env` 또는 secrets에만 둡니다. 저장소, 채팅, 스크린샷에 노출하지 않습니다.
- 개발용 봇 토큰과 운영용 봇 토큰을 분리합니다 (같은 토큰을 두 곳에서 동시에 실행 금지).
- 내부 업무 데이터는 허용된 모델에만 보냅니다. 자세한 내용은 `docs/security.md`.
