@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Missing .venv. Run setup.ps1 first.
  exit /b 1
)
".venv\Scripts\python.exe" "scripts\check_runtime.py" --profile core
if errorlevel 1 (
  echo Required runtime files are missing or different. See SETUP_GUIDE.md.
  exit /b 2
)
".venv\Scripts\python.exe" -m streamlit run streamlit_app.py %*
exit /b %errorlevel%
