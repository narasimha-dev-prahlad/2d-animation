@echo off
cd /d "%~dp0"
echo Live preview at http://localhost:8080  - click the video to play with sound. Close this window to stop.
start "" http://localhost:8080/index.html
npx --yes http-server -p 8080 -c-1 .
