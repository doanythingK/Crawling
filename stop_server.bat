@echo off
setlocal

set "PROJECT_DIR=%~dp0"
set "PID_FILE=%PROJECT_DIR%output\server.pid"

if exist "%PID_FILE%" (
  for /f %%P in (%PID_FILE%) do set "SERVER_PID=%%P"
)

if defined SERVER_PID (
  echo Stopping server process %SERVER_PID%...
  powershell -NoProfile -ExecutionPolicy Bypass -Command "Stop-Process -Id %SERVER_PID% -ErrorAction SilentlyContinue"
  del "%PID_FILE%" >nul 2>nul
  echo Server stopped.
  pause
  exit /b 0
)

echo No saved PID was found. Trying to stop Python processes using src\web_app.py...
powershell -NoProfile -ExecutionPolicy Bypass -Command "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*src\web_app.py*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -ErrorAction SilentlyContinue }"
echo Done.
pause
