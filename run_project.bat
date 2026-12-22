@echo off
title AURA Academic Rules Assistant
cd /d "%~dp0"
if not exist .venv (
  echo Creating Python environment...
  py -3 -m venv .venv
)
call .venv\Scripts\activate
echo Installing project dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt
echo.
echo Make sure Ollama is running and the model is available.
echo Starting AURA at http://127.0.0.1:8000
start "" http://127.0.0.1:8000
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
pause
