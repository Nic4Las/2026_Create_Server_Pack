@echo off
powershell -NoProfile -File "%~dp0update.ps1" %*
set rc=%errorlevel%
pause
exit /b %rc%
