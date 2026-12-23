@echo off
cd /d "%~dp0"
if not exist node_modules call npm install
node pauses.js
echo.
echo Copy everything above and paste it back to the AI.
pause
