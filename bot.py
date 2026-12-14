import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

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