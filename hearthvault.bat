@echo off
REM Starts Hearthvault and opens it in your browser.
REM Keep this window open while you use it; close it to stop Hearthvault.
REM Keep this file next to hearthvault.py and the web folder.
REM
REM Options can be added after the file name, for example:
REM   --port 8800   --no-browser   --data-dir "D:\AI chats"

cd /d "%~dp0"
title Hearthvault
py -3 hearthvault.py %*
if errorlevel 1 (
    echo.
    echo Hearthvault stopped with an error - see the message above.
    pause
)
