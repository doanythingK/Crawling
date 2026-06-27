@echo off
setlocal

set "PROJECT_DIR=%~dp0"
set "VENV_PY=%PROJECT_DIR%.venv\Scripts\python.exe"

py -3 --version >nul 2>nul
if errorlevel 1 (
  echo Python was not found.
  echo Run install_python.bat first.
  pause
  exit /b 1
)

echo Creating virtual environment...
if not exist "%VENV_PY%" (
  if exist "%PROJECT_DIR%.venv" (
    echo Removing incompatible virtual environment...
    rmdir /s /q "%PROJECT_DIR%.venv"
  )
  py -3 -m venv "%PROJECT_DIR%.venv"
)

if not exist "%VENV_PY%" (
  echo Failed to create virtual environment.
  pause
  exit /b 1
)

echo Installing Python dependencies...
"%VENV_PY%" -m pip install --upgrade pip
"%VENV_PY%" -m pip install -r "%PROJECT_DIR%requirements.txt"

if errorlevel 1 (
  echo.
  echo Dependency installation failed.
  pause
  exit /b 1
)

echo.
echo Dependencies are ready.
pause
