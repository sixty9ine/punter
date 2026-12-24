@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Virtual environment not found. Follow WINDOWS_SETUP.md first.
    pause
    exit /b 1
)
echo Starting Punter backend on http://127.0.0.1:8000 ...
echo Keep this window open while /book-bet/ is live.
".venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --proxy-headers
pause
