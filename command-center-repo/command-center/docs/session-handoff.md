# 세션 인계 (새 대화 시작 시 붙여넣기용)

> 갱신: 2026-12-14

```
프로젝트: 사령탑1 (command-center)
상태: Discord 서버 '사령탑', 봇 '사령탑-봇' 구축 완료. !ping 응답 확인(M1).
구성: Discord(명령·알림) + Notion(DB, 새 워크스페이스) + 여러 AI
AI 역할 구상: Claude 무료=설계·관제·프롬프팅(수동), GPT 유료=코딩·복잡한 설계,
              Gemini 부분 유료=업무 정리(Notion 정리, DB 구조화 등), DeepSeek 등=정보 추출·자료 정리
환경 방침: 회사 PC 사용 중단 -> 개인 노트북/Codespaces에서 개발, 운영은 클라우드 서버(예정)
저장: GitHub 비공개 저장소 (이 레포)
다음 작업: Step 1.5(환경 이전) 후 Step 2-A (봇에 Gemini 연결, !질문)
주의: 토큰/API 키는 .env 또는 secrets로만 관리, 채팅 노출 금지
```

## 갱신 방법
세션을 마칠 때 위 블록의 "상태"와 "다음 작업"을 최신으로 고친다 (`.claude/skills/session-handoff` 참고).
