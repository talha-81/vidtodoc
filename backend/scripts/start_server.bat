@echo off
SETLOCAL

:: Set project root
SET "PROJECT_ROOT=%~dp0.."
CD /D "%PROJECT_ROOT%"

:: Activate virtual environment
SET "PYTHON_EXE=python"
IF EXIST "venv\Scripts\activate.bat" (
    ECHO Activating local virtual environment...
    CALL "venv\Scripts\activate.bat"
    SET "PYTHON_EXE=venv\Scripts\python.exe"
) ELSE IF EXIST "..\venv\Scripts\activate.bat" (
    ECHO Activating parent virtual environment...
    CALL "..\venv\Scripts\activate.bat"
    SET "PYTHON_EXE=..\venv\Scripts\python.exe"
) ELSE (
    ECHO Virtual environment not found. Using system Python...
)

:: Check for .env file
IF NOT EXIST ".env" (
    ECHO [ERROR] Configuration file .env not found!
    ECHO [INFO] Please copy .env.production.example to .env and configure it.
    EXIT /B 1
)

:: Debug info
ECHO Current Directory: %CD%
WHERE python
python --version

:: Configuration
SET "HOST=0.0.0.0"
SET "PORT=8000"
SET "WORKERS=4"

:: Run Database Migrations before starting
IF EXIST "scripts\init_db.py" (
    ECHO [INFO] Checking database and running migrations...
    "%PYTHON_EXE%" scripts\init_db.py || (
        ECHO [ERROR] Database initialization failed.
        EXIT /B 1
    )
) ELSE (
    ECHO [WARNING] Database initialization script not found at scripts\init_db.py. Skipping.
)

:: Run Uvicorn with production settings
ECHO Starting Vid2Doc Backend on port %PORT% with %WORKERS% workers...
:: Run Uvicorn with production settings
ECHO Starting Vid2Doc Backend on port %PORT% with %WORKERS% workers...
"%PYTHON_EXE%" -m uvicorn main:app --host %HOST% --port %PORT% --workers %WORKERS% --proxy-headers || (
    ECHO Uvicorn failed to start!
    EXIT /B 1
)

ENDLOCAL
