---
name: session-handoff
description: 작업 세션을 마칠 때 현재 상태와 다음 작업을 docs/session-handoff.md와 로드맵에 정리하는 스킬. 사용자가 "세션 마무리", "인계 정리", "오늘 작업 정리"를 요청할 때 사용한다.
---

# session-handoff: 세션 마무리

## 절차
1. 이번 세션에서 바뀐 것(완료한 일, 새 결정, 막힌 점)을 정리한다.
2. `docs/roadmap.md`의 체크 상태를 갱신한다.
3. 새 결정이 있으면 `docs/decisions.md`에 날짜와 함께 한 줄 추가한다.
4. `docs/session-handoff.md`의 붙여넣기 블록에서 "상태"와 "다음 작업"을 최신으로 고친다.
5. 새 장애와 해결법이 있으면 `docs/troubleshooting.md`에 추가한다.

## 금지
토큰, API 키, 개인정보, 내부 업무 데이터를 문서에 쓰지 않는다.
