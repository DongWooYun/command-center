# 에이전트 프롬프트

역할별 프롬프트를 파일 하나씩 관리합니다. 봇의 `AGENTS` 설정표가 이 파일 내용을 시스템 지시문으로 읽어 쓰는 구조를 목표로 합니다.

| 파일 | 담당 모델(초안) | 역할 |
|---|---|---|
| `claude-control.md` | Claude (채팅 앱, 수동) | 관제·설계·프롬프팅 |
| `gpt-coder.md` | GPT | 코딩, 복잡한 설계 |
| `gemini-organizer.md` | Gemini | 업무 정리, DB 구조화, 동기화 |
| `deepseek-extractor.md` | DeepSeek 등 | 정보 추출, 자료 정리 (공개·연습용 데이터만) |

역할 구성은 확정 전 초안이므로 `docs/decisions.md`에서 결정 후 수정합니다.
