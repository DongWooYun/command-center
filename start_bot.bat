@echo off
chcp 65001 >nul
title command-center bot
cd /d "%~dp0"

set "PY=python"
where python >nul 2>nul
if errorlevel 1 set "PY=%USERPROFILE%\anaconda3\python.exe"

echo Starting bot... Keep this window open. Press Ctrl+C to stop.
"%PY%" -m bot.bot

echo.
echo Bot stopped.
pause
