@echo off
REM Starts Local AI Chat and opens it in your browser.
REM Keep this window open while you use it; close it to stop Local AI Chat.
REM Keep this file next to local_ai_chat.py and the web folder.
REM
REM Options can be added after the file name, for example:
REM   --port 8800   --no-browser   --data-dir "D:\AI chats"

cd /d "%~dp0"
title Local AI Chat
py -3 local_ai_chat.py %*
if errorlevel 1 (
    echo.
    echo Local AI Chat stopped with an error - see the message above.
    pause
)
