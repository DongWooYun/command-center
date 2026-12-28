"""사령탑1 봇: !질문, 외부 AI 세션 기록(!외부/!복귀), #오류-로그 전송."""

import asyncio
import os
import traceback

import discord
from discord.ext import commands
from dotenv import load_dotenv

from bot import external_session
from bot.llm_router import ModelAdapterError, ask_model

try:
    from scripts import work_log

    notion_log_error = work_log.log_error
except Exception as import_exc:  # 기록 모듈 문제로 봇이 죽지 않게 한다
    work_log = None
    notion_log_error = None
    print(f"[경고] Notion 작업 로그 모듈을 불러오지 못했습니다: {import_exc}")

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
ERROR_CHANNEL_NAME = "오류-로그"
DEFAULT_SYSTEM_PROMPT = (
    "당신은 사령탑1 에이전트의 두뇌입니다. "
    "사용자의 질문에 한국어로 정확하고 핵심 위주로 답하세요."
)

if not DISCORD_TOKEN:
    raise SystemExit("DISCORD_TOKEN이 없습니다. .env 또는 환경변수를 확인하세요.")

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

_background_tasks: set[asyncio.Task] = set()


def _mask_secrets(text: str) -> str:
    """Notion에 남길 문자열에서 비밀 값을 가린다."""
    for env_name in ("DISCORD_TOKEN", "GEMINI_API_KEY", "NOTION_TOKEN", "NOTION_WORK_LOG_DB_ID"):
        value = os.getenv(env_name)
        if value:
            text = text.replace(value, "***")
    return text


async def _record_notion_error(command_label: str, error_detail: str) -> None:
    """Notion 작업 로그에 오류를 기록한다. 실패해도 봇 동작에 영향을 주지 않는다."""
    if notion_log_error is None:
        return
    try:
        await asyncio.wait_for(
            asyncio.to_thread(
                notion_log_error,
                "기타",
                _mask_secrets(error_detail),
                ref_files="bot/bot.py",
                title=f"{command_label} 오류",
            ),
            timeout=20,
        )
    except Exception as exc:
        print(f"[work_log] Notion 오류 기록 실패: {_mask_secrets(str(exc))}")


async def send_error_log(
    guild: discord.Guild | None,
    command_label: str,
    error_detail: str,
    tb_text: str = "",
) -> None:
    """오류 내용을 콘솔, Notion 작업 로그, #오류-로그 채널에 기록한다."""
    print(f"[ERROR] {command_label}: {error_detail}")
    if tb_text:
        print(tb_text)

    # Notion 기록은 백그라운드로 실행해 Discord 응답을 지연시키지 않는다.
    task = asyncio.create_task(_record_notion_error(command_label, error_detail))
    _background_tasks.add(task)
    task.add_done_callback(_background_tasks.discard)

    if guild is None:
        return

    error_channel = discord.utils.get(guild.text_channels, name=ERROR_CHANNEL_NAME)
    if error_channel is None:
        return

    message = f"**[{command_label} 오류]**\n• 사유: `{error_detail}`"
    if tb_text:
        message += f"\n```text\n{tb_text[-1100:]}\n```"

    await error_channel.send(message[:1950])


def split_message(text: str, chunk_size: int = 1900) -> list[str]:
    """Discord 메시지 2,000자 제한에 맞춰 문자열을 나눈다."""
    if len(text) <= chunk_size:
        return [text]
    return [text[i : i + chunk_size] for i in range(0, len(text), chunk_size)]


@bot.event
async def on_ready() -> None:
    print(f"로그인 성공: {bot.user}")


@bot.command()
async def ping(ctx: commands.Context) -> None:
    await ctx.send("pong! 사령탑1 작동 중")


@bot.command(name="질문")
async def ask_question(ctx: commands.Context, *, prompt: str | None = None) -> None:
    if not prompt or not prompt.strip():
        await ctx.send("사용법: `!질문 궁금한 내용을 입력하세요`")
        return

    async with ctx.typing():
        try:
            response_text = await ask_model(
                name="gemini",
                system=DEFAULT_SYSTEM_PROMPT,
                prompt=prompt.strip(),
            )
            for part in split_message(response_text):
                await ctx.send(part)
        except ModelAdapterError as exc:
            await ctx.send("질문 처리 중 오류가 발생했습니다. `#오류-로그` 채널을 확인해 주세요.")
            await send_error_log(ctx.guild, "!질문", str(exc))
        except Exception as exc:
            tb_text = traceback.format_exc()
            await ctx.send("예상치 못한 오류가 발생했습니다. `#오류-로그` 채널을 확인해 주세요.")
            await send_error_log(ctx.guild, "!질문(예상치 못한 예외)", str(exc), tb_text)


if work_log is not None:
    external_session.register(bot, work_log.log_start, work_log.log_end, _mask_secrets)


if __name__ == "__main__":
    bot.run(DISCORD_TOKEN)
