@echo off
setlocal

set "PROJECT_DIR=%~dp0"
set "VENV_PY=%PROJECT_DIR%.venv\Scripts\python.exe"
set "APP_URL=http://127.0.0.1:5000"
set "PID_FILE=%PROJECT_DIR%output\server.pid"
set "LOG_FILE=%PROJECT_DIR%output\server.log"
set "ERR_FILE=%PROJECT_DIR%output\server.err.log"

if not exist "%VENV_PY%" (
  echo Dependencies are not installed.
  echo Running install_dependencies.bat...
  call "%PROJECT_DIR%install_dependencies.bat"
)

if not exist "%VENV_PY%" (
  echo Python virtual environment was not found.
  pause
  exit /b 1
)

if not exist "%PROJECT_DIR%output" mkdir "%PROJECT_DIR%output"

powershell -NoProfile -ExecutionPolicy Bypass -Command "try { Invoke-WebRequest -UseBasicParsing '%APP_URL%' -TimeoutSec 2 | Out-Null; exit 0 } catch { exit 1 }"
if not errorlevel 1 (
  echo Server is already responding.
  start "" "%APP_URL%"
  pause
  exit /b 0
)

echo Starting LIKMS crawler server...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$p = Start-Process -FilePath '%VENV_PY%' -ArgumentList 'src\web_app.py' -WorkingDirectory '%PROJECT_DIR%' -RedirectStandardOutput '%LOG_FILE%' -RedirectStandardError '%ERR_FILE%' -WindowStyle Minimized -PassThru; Set-Content -Path '%PID_FILE%' -Value $p.Id"

if errorlevel 1 (
  echo.
  echo Server start failed.
  pause
  exit /b 1
)

timeout /t 2 /nobreak >nul
start "" "%APP_URL%"

echo.
echo Server URL: %APP_URL%
echo Log file: %LOG_FILE%
pause
