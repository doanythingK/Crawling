@echo off
setlocal

echo Checking Python...
py -3 --version >nul 2>nul
if not errorlevel 1 (
  py -3 --version
  echo Python is already installed.
  pause
  exit /b 0
)

where winget >nul 2>nul
if not errorlevel 1 (
  echo Installing Python 3.12 with winget...
  winget install -e --id Python.Python.3.12 --scope user
  goto :check_install
)

echo winget was not found. Downloading Python installer...
if not exist "%~dp0installers" mkdir "%~dp0installers"
powershell -NoProfile -ExecutionPolicy Bypass -Command "Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.12.8/python-3.12.8-amd64.exe' -OutFile '%~dp0installers\python-3.12.8-amd64.exe'"
if errorlevel 1 (
  echo Download failed. Opening the official Python download page instead.
  start "" "https://www.python.org/downloads/windows/"
  pause
  exit /b 1
)

echo Running Python installer...
"%~dp0installers\python-3.12.8-amd64.exe" /quiet InstallAllUsers=0 PrependPath=1 Include_test=0

:check_install

if errorlevel 1 (
  echo.
  echo Python installation failed.
  pause
  exit /b 1
)

echo.
echo Python installation finished.
echo If Python is not detected immediately, close this window and run the next batch file again.
pause
