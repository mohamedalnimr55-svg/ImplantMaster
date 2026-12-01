@echo off
setlocal
cd /d "%~dp0"
echo Implant Master - local debug APK builder
echo The bundled PowerShell script runs with a process-only policy override.
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\Build-Windows.ps1"
set "BUILD_RESULT=%ERRORLEVEL%"
if not "%BUILD_RESULT%"=="0" echo Build did not complete. Read the log path shown above.
pause
exit /b %BUILD_RESULT%
