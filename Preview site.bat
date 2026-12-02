@echo off
rem Builds the site and opens it in your browser. Nothing goes online.
cd /d "%~dp0"
py -3 build.py || (pause & exit /b 1)
start "" http://localhost:8138/
echo.
echo The preview is running. Close this window when you are done looking.
py -3 -m http.server 8138 --directory docs
