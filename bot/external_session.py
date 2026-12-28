"""외부 AI 세션 전환·복귀 기록 명령 (!외부 / !복귀).

- !외부 → Notion '작업 로그'에 START, !복귀 → END로 기록한다.
- 진행 중인 세션은 data/external_session.json에 저장해 봇을 껐다 켜도 이어진다
  (data/는 .gitignore 대상이라 저장소에 올라가지 않는다).
"""

import asyncio
import json
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

import discord
from discord.ext import commands

STATE_PATH = Path(__file__).resolve().parent.parent / "data" / "external_session.json"
STEP_NAME = "기타"
TIMEOUT_SEC = 20

USAGE_OUT = (
    "사용법: `!외부 AI이름 주제 | 넘어가는 이유`\n"
    "예: `!외부 Gemini M3 설계 | 심화 조사`  (이유는 생략 가능)"
)
USAGE_BACK = (
    "사용법: `!복귀 결론 | 참조 파일 | 다음 할 일`\n"
    "예: `!복귀 명령 2개로 기록하기로 확정`  (참조 파일, 다음 할 일은 생략 가능)"
)

_lock = asyncio.Lock()


def load_session() -> dict | None:
    try:
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))["session"]
    except (OSError, ValueError, KeyError, TypeError):
        return None


def save_session(session: dict | None) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(
        json.dumps({"session": session}, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def split_fields(text: str, count: int) -> list[str]:
    """'|'로 나눈 값을 count개로 맞춘다. 부족하면 빈 문자열로 채운다."""
    parts = [part.strip() for part in text.split("|", count - 1)]
    return parts + [""] * (count - len(parts))


async def _record(func: Callable[..., bool], **kwargs) -> bool:
    """동기 기록 함수를 별도 스레드에서 실행한다. 실패하면 False."""
    try:
        return await asyncio.wait_for(asyncio.to_thread(func, **kwargs), TIMEOUT_SEC)
    except Exception as exc:
        print(f"[external_session] 기록 실패: {type(exc).__name__}")
        return False


def register(
    bot: commands.Bot,
    log_start: Callable[..., bool],
    log_end: Callable[..., bool],
    mask: Callable[[str], str],
) -> None:
    """봇에 !외부, !복귀 명령을 등록한다."""

    async def reply(ctx: commands.Context, text: str) -> None:
        await ctx.send(text[:1900], allowed_mentions=discord.AllowedMentions.none())

    @bot.command(name="외부")
    async def go_out(ctx: commands.Context, *, text: str = "") -> None:
        async with _lock:
            current = load_session()
            if current:
                await reply(
                    ctx,
                    f"진행 중인 외부 세션이 있습니다: **{current['ai']} / {current['topic']}** "
                    f"({current['started']} 시작)\n`!복귀 결론`으로 먼저 마무리해 주세요.",
                )
                return

            head, reason = split_fields(mask(text), 2)
            ai, _, topic = head.partition(" ")
            topic = topic.strip()
            if not ai or not topic:
                await reply(ctx, USAGE_OUT)
                return

            async with ctx.typing():
                ok = await _record(
                    log_start,
                    step=STEP_NAME,
                    plan=f"외부 세션: {ai} / 주제: {topic} / 이유: {reason or '-'}",
                    title=f"[외부] {ai} - {topic}",
                )
            if not ok:
                await reply(ctx, "Notion 기록에 실패했습니다. 잠시 후 다시 시도해 주세요.")
                return

            started = datetime.now().strftime("%m-%d %H:%M")
            save_session({"ai": ai, "topic": topic, "started": started})
            await reply(ctx, f"START 기록 완료: **{ai} / {topic}**\n돌아오면 `!복귀 결론`을 입력하세요.")

    @bot.command(name="복귀")
    async def come_back(ctx: commands.Context, *, text: str = "") -> None:
        async with _lock:
            current = load_session()
            if not current:
                await reply(ctx, f"진행 중인 외부 세션이 없습니다.\n{USAGE_OUT}")
                return

            result, files, next_todo = split_fields(mask(text), 3)
            if not result:
                await reply(ctx, f"진행 중: **{current['ai']} / {current['topic']}**\n{USAGE_BACK}")
                return

            async with ctx.typing():
                ok = await _record(
                    log_end,
                    step=STEP_NAME,
                    done_point=f"외부 세션: {current['ai']} / 결론: {result}",
                    ref_files=files,
                    next_todo=next_todo,
                    title=f"[복귀] {current['ai']} - {current['topic']}",
                )
            if not ok:
                await reply(ctx, "Notion 기록에 실패했습니다. 세션은 유지되니 다시 시도해 주세요.")
                return

            save_session(None)
            await reply(ctx, f"END 기록 완료: **{current['ai']} / {current['topic']}**\n결론: {result}")
