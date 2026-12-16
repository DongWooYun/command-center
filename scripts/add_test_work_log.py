from datetime import datetime, timezone
import os
from dotenv import load_dotenv
import requests

load_dotenv()

token = os.getenv("NOTION_TOKEN")
db_id = os.getenv("NOTION_WORK_LOG_DB_ID")

if not token or not db_id:
    raise RuntimeError(".env에 NOTION_TOKEN과 NOTION_WORK_LOG_DB_ID를 설정해 주세요.")

now_iso = datetime.now(timezone.utc).astimezone().isoformat()

url = "https://api.notion.com/v1/pages"
headers = {
    "Authorization": f"Bearer {token}",
    "Notion-Version": "2022-06-28",
    "Content-Type": "application/json",
}

payload = {
    "parent": {"database_id": db_id},
    "properties": {
        "이름": {
            "title": [
                {
                    "text": {
                        "content": "Step 2-B 작업 로그 DB 연결 테스트"
                    }
                }
            ]
        },
        "시각": {
            "date": {
                "start": now_iso
            }
        },
        "구분": {
            "select": {
                "name": "END"
            }
        },
        "단계": {
            "select": {
                "name": "Step 2-B"
            }
        },
        "완료 지점": {
            "rich_text": [
                {
                    "text": {
                        "content": "Notion 통합 연결 및 작업 로그 DB 속성 구성 확인 완료"
                    }
                }
            ]
        },
        "참조 파일": {
            "rich_text": [
                {
                    "text": {
                        "content": "scripts/add_work_log_props.py, scripts/add_test_work_log.py"
                    }
                }
            ]
        },
        "다음 할 일": {
            "rich_text": [
                {
                    "text": {
                        "content": "작업 로그 자동 기록 연동 및 기준 문서(roadmap/session-handoff) 갱신"
                    }
                }
            ]
        },
    },
}

res = requests.post(url, headers=headers, json=payload, timeout=15)
res.raise_for_status()
created = res.json()
print("테스트 로그 생성 완료. Page ID:", created.get("id"))