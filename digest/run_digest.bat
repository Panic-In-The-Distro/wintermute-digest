@echo off
REM Run the digest and append output to digest.log (double-click or Task Scheduler).
cd /d "%~dp0"
python news_digest.py >> ..\digest.log 2>&1
