@echo off
REM Legal Hold Manager — one-command startup for Windows

cd /d "%~dp0"

if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
)

call .venv\Scripts\activate.bat

echo Installing dependencies...
pip install -e . --quiet

echo Initializing database...
python -m lhm_app.seed

echo Starting API server on port 8000...
start /B "" uvicorn lhm_app.main:app --host 0.0.0.0 --port 8000

timeout /t 5 /nobreak > nul

echo Starting frontend on port 8501...
start /B "" streamlit run lhm_frontend/app.py --server.port 8501

timeout /t 3 /nobreak > nul
start http://localhost:8501

echo.
echo Legal Hold Manager is running!
echo   Frontend: http://localhost:8501
echo   API docs: http://localhost:8000/docs
echo.
echo Default login: admin@acmecorp.com / admin123
echo.
echo You can shut down from the app's sidebar, or press any key here to stop all services.
pause > nul

echo Shutting down...
taskkill /F /IM uvicorn.exe 2>nul
taskkill /F /IM streamlit.exe 2>nul
echo Stopped.
