import os
from dotenv import load_dotenv
import requests

load_dotenv()

token = os.getenv("NOTION_TOKEN")
db_id = os.getenv("NOTION_WORK_LOG_DB_ID")

if not token or not db_id:
    raise RuntimeError(".env에 NOTION_TOKEN과 NOTION_WORK_LOG_DB_ID를 설정해 주세요.")

url = f"https://api.notion.com/v1/databases/{db_id}"
headers = {
    "Authorization": f"Bearer {token}",
    "Notion-Version": "2022-06-28",
    "Content-Type": "application/json",
}

payload = {
    "properties": {
        "시각": {"date": {}},
        "구분": {
            "select": {
                "options": [
                    {"name": "START", "color": "green"},
                    {"name": "END", "color": "orange"},
                    {"name": "오류", "color": "red"},
                ]
            }
        },
        "단계": {
            "select": {
                "options": [
                    {"name": "Step 2-A", "color": "blue"},
                    {"name": "Step 2-B", "color": "purple"},
                    {"name": "Step 2-C", "color": "yellow"},
                    {"name": "기타", "color": "gray"},
                ]
            }
        },
        "완료 지점": {"rich_text": {}},
        "참조 파일": {"rich_text": {}},
        "다음 할 일": {"rich_text": {}},
    }
}

res = requests.patch(url, headers=headers, json=payload, timeout=15)
res.raise_for_status()
print("작업 로그 DB 속성 추가 완료")