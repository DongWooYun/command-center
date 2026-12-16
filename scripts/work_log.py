"""작업 로그 공용 기록 모듈 (Notion '작업 로그' DB).

- 토큰/DB ID는 .env에서만 읽고, 출력에는 절대 찍지 않는다.
- 기록에 실패해도 예외를 던지지 않고 False를 반환한다 (본 작업을 막지 않기 위해).
"""
from datetime import datetime, timezone
import os

import requests
from dotenv import load_dotenv

load_dotenv()

_NOTION_URL = "https://api.notion.com/v1/pages"
_NOTION_VERSION = "2022-06-28"


def _mask(text, secrets):
    """출력할 문자열에서 비밀 값을 가린다."""
    text = str(text)
    for s in secrets:
        if s:
            text = text.replace(s, "***")
    return text


def _rich_text(value):
    return {"rich_text": [{"text": {"content": str(value)[:2000]}}]}


def _write_log(kind, step, title, done_point=None, ref_files=None, next_todo=None):
    """Notion 작업 로그 DB에 1건 기록한다. 성공 True / 실패 False."""
    token = os.getenv("NOTION_TOKEN")
    db_id = os.getenv("NOTION_WORK_LOG_DB_ID")
    if not token or not db_id:
        print("[work_log] .env 설정이 없어 로그를 기록하지 않았습니다.")
        return False

    now_iso = datetime.now(timezone.utc).astimezone().isoformat()

    properties = {
        "이름": {"title": [{"text": {"content": str(title)[:2000]}}]},
        "시각": {"date": {"start": now_iso}},
        "구분": {"select": {"name": kind}},
        "단계": {"select": {"name": step}},
    }
    if done_point:
        properties["완료 지점"] = _rich_text(done_point)
    if ref_files:
        properties["참조 파일"] = _rich_text(ref_files)
    if next_todo:
        properties["다음 할 일"] = _rich_text(next_todo)

    headers = {
        "Authorization": f"Bearer {token}",
        "Notion-Version": _NOTION_VERSION,
        "Content-Type": "application/json",
    }
    payload = {"parent": {"database_id": db_id}, "properties": properties}

    try:
        res = requests.post(_NOTION_URL, headers=headers, json=payload, timeout=15)
        res.raise_for_status()
        return True
    except requests.RequestException as e:
        detail = ""
        resp = getattr(e, "response", None)
        if resp is not None:
            detail = " | " + resp.text[:300]
        print("[work_log] 기록 실패:", _mask(f"{e}{detail}", [token, db_id]))
        return False


def log_end(step, done_point, ref_files=None, next_todo=None, title=None):
    """작업 종료(END) 기록."""
    return _write_log(
        "END", step, title or f"{step} 종료",
        done_point=done_point, ref_files=ref_files, next_todo=next_todo,
    )



def log_start(step, plan=None, ref_files=None, title=None):
    """작업 시작(START) 기록. plan은 '이번에 할 일' 한 줄 요약."""
    return _write_log(
        "START", step, title or f"{step} 시작",
        done_point=plan, ref_files=ref_files,
    )


def log_error(step, error, ref_files=None, next_todo=None, title=None):
    """오류(오류) 기록. error는 문자열 또는 예외 객체.

    토큰/DB ID가 오류 문자열에 섞여 있으면 기록 전에 가린다.
    """
    secrets = [os.getenv("NOTION_TOKEN"), os.getenv("NOTION_WORK_LOG_DB_ID")]
    message = _mask(error, secrets)[:1500]
    return _write_log(
        "오류", step, title or f"{step} 오류",
        done_point=f"오류: {message}", ref_files=ref_files, next_todo=next_todo,
    )