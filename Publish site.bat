@echo off
rem Builds the site and sends it to wedgevault.com. Live about a minute later.
cd /d "%~dp0"
if not exist ".git" (echo This folder is not connected to GitHub yet. & pause & exit /b 1)
py -3 build.py || (pause & exit /b 1)
git add -A
git commit -m "Update site"
git push
echo.
echo Done. Give it a minute, then refresh wedgevault.com.
pause
