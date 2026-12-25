@echo off
cd /d "%~dp0"
python -m venv .venv
if errorlevel 1 goto error
call .venv\Scripts\activate.bat
python -m pip install -r requirements.txt
if errorlevel 1 goto error
python -m playwright install chromium
if errorlevel 1 goto error
if not exist .env copy .env.example .env
echo Setup complete. Edit .env with your OpenRouter key and verified vision model ID.
pause
exit /b 0
:error
echo Setup failed. Check Python installation and internet connection.
pause
exit /b 1
