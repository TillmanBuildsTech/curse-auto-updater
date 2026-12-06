@echo off
REM Double-click this to update all your WoW addons via CurseForge.
REM It launches CurseForge with the required flag (if needed), then clicks "Update all".
cd /d "%~dp0"
uv run update.py %*
echo.
echo ---------------------------------------------
echo Done. You can close this window.
pause >nul
