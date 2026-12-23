@echo off
cd /d "%~dp0"
echo ==================================================
echo    AI WITH SHANE - 3D EXPLAINER SHORTS  (Render Engine)
echo    Skill File Design by: AI WITH SHANE (YouTube Creator)
echo ==================================================
where node >nul 2>nul
if errorlevel 1 (
  echo Node.js is not installed. Install the LTS version from https://nodejs.org then run this file again.
  pause
  exit /b
)
if not exist audio\voiceover.mp3 (
  echo Put your MP3 in the audio folder and name it voiceover.mp3
  pause
  exit /b
)
if not exist node_modules (
  echo Installing render tools - first time only, a few minutes...
  call npm install
)
echo Rendering 1080x1920 30fps video...
node render.js
echo.
echo Your video: AI_with_Shane_3D_Explainer.mp4
pause
