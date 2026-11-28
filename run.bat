@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
    py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
    if not errorlevel 1 (
        py -3 -m venv .venv
    ) else (
        python -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
        if errorlevel 1 (
            echo Python 3.10 or newer could not be started.
            echo Install Python from https://www.python.org/downloads/ and enable "Add Python to PATH".
            pause
            exit /b 1
        )
        python -m venv .venv
    )
    if not exist .venv\Scripts\python.exe (
        echo Could not create the virtual environment. Check the Python installation and folder permissions.
        pause
        exit /b 1
    )
)
.venv\Scripts\python.exe -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
if errorlevel 1 (
    echo The virtual environment cannot start. Delete the .venv folder and run this script again.
    pause
    exit /b 1
)
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 (
    echo Dependency installation failed. Check your internet connection and try again.
    pause
    exit /b 1
)
.venv\Scripts\python.exe manage.py migrate
if errorlevel 1 (
    echo Database setup failed. Read the error above and try again.
    pause
    exit /b 1
)
echo Open http://127.0.0.1:8000/ in your browser.
.venv\Scripts\python.exe manage.py runserver
