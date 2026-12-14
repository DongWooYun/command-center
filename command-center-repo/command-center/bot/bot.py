"""사령탑1 - Step 1: 명령 -> 응답 뼈대 (!ping)"""
import os

import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()  # 상위 폴더의 .env도 자동으로 찾음. 없으면 환경변수(Codespaces secrets 등)를 사용
TOKEN = os.getenv("DISCORD_TOKEN")

if not TOKEN:
    raise SystemExit("DISCORD_TOKEN이 없습니다. .env 파일 또는 환경변수를 확인하세요.")

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    print(f"로그인 성공: {bot.user}")


@bot.command()
async def ping(ctx):
    await ctx.send("pong! 사령탑1 작동 중")


bot.run(TOKEN)
