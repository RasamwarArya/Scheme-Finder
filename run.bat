@echo off
REM ============================================================
REM  Scheme Finder - one-click launcher
REM  Starts the FastAPI backend (serves the website + API)
REM  then opens the browser.
REM ============================================================
cd /d "%~dp0"
setlocal

echo.
echo  ==============================================
echo   Scheme Finder - AI Scheme Finder for
echo   Rural and Low-Literacy Users
echo  ==============================================
echo.

REM --- pick a python that has the dependencies ---
set "PY="
python -c "import fastapi, uvicorn, streamlit" >nul 2>nul
if %errorlevel%==0 (
    set "PY=python"
) else (
    C:\Python314\python.exe -c "import fastapi, uvicorn, streamlit" >nul 2>nul
    if %errorlevel%==0 (
        set "PY=C:\Python314\python.exe"
    ) else (
        echo  Python with dependencies not found.
        echo  Run:  python -m pip install -r requirements.txt
        pause
        exit /b 1
    )
)

echo  Using: %PY%
echo.

REM --- refresh the corpus snapshot for the static website ---
echo  [1/3] Refreshing website data snapshot...
"%PY%" scripts\build_web_snapshot.py >nul 2>nul
if errorlevel 1 echo         (skipped - using the existing snapshot)

REM --- start the API + website ---
echo  [2/3] Starting the web server on port 8000 ...
start "Scheme Finder API" cmd /k "%PY% -m uvicorn api.main:app --host 127.0.0.1 --port 8000"
timeout /t 6 /nobreak >nul

REM --- open the browser ---
echo  [3/3] Opening http://127.0.0.1:8000
start "" http://127.0.0.1:8000

echo.
echo  Website  : http://127.0.0.1:8000
echo  API docs : http://127.0.0.1:8000/docs
echo.
echo  To run the Streamlit demo too, in this window type:
echo     %PY% -m streamlit run ui\app.py --server.port 8501
echo.
pause
