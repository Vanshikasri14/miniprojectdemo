@echo off
REM Comprehensive Diagnostic Script for Windows
REM This checks for common issues and provides fixes

echo ================================================================
echo    AutoML Platform - Diagnostic Tool
echo ================================================================
echo.

echo Running comprehensive diagnostics...
echo.

REM Create log file
set LOGFILE=diagnostic-report.txt
echo AutoML Platform Diagnostic Report > %LOGFILE%
echo Generated: %date% %time% >> %LOGFILE%
echo. >> %LOGFILE%

REM Check 1: Python
echo [1/15] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found >> %LOGFILE%
    echo [X] Python NOT installed
    echo     Fix: Download from https://www.python.org/downloads/
) else (
    python --version >> %LOGFILE%
    python --version
    echo [OK] Python installed
)
echo.

REM Check 2: pip
echo [2/15] Checking pip...
pip --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] pip not found >> %LOGFILE%
    echo [X] pip NOT installed
) else (
    pip --version >> %LOGFILE%
    echo [OK] pip installed
)
echo.

REM Check 3: Node.js
echo [3/15] Checking Node.js...
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js not found >> %LOGFILE%
    echo [X] Node.js NOT installed
    echo     Fix: Download from https://nodejs.org/
) else (
    node --version >> %LOGFILE%
    node --version
    echo [OK] Node.js installed
)
echo.

REM Check 4: npm
echo [4/15] Checking npm...
npm --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] npm not found >> %LOGFILE%
    echo [X] npm NOT installed
) else (
    npm --version >> %LOGFILE%
    echo [OK] npm installed
)
echo.

REM Check 5: Docker
echo [5/15] Checking Docker...
docker --version >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Docker not found >> %LOGFILE%
    echo [!] Docker NOT installed (optional)
) else (
    docker --version >> %LOGFILE%
    docker --version
    echo [OK] Docker installed
    
    REM Check if Docker is running
    docker ps >nul 2>&1
    if errorlevel 1 (
        echo [ERROR] Docker not running >> %LOGFILE%
        echo [X] Docker is installed but NOT running
        echo     Fix: Start Docker Desktop
    ) else (
        echo [OK] Docker is running
    )
)
echo.

REM Check 6: Git
echo [6/15] Checking Git...
git --version >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Git not found >> %LOGFILE%
    echo [!] Git NOT installed (optional)
) else (
    git --version >> %LOGFILE%
    echo [OK] Git installed
)
echo.

REM Check 7: Project structure
echo [7/15] Checking project structure...
if exist "backend" (
    echo [OK] backend/ directory exists
) else (
    echo [ERROR] backend/ directory missing >> %LOGFILE%
    echo [X] backend/ directory NOT found
)

if exist "frontend" (
    echo [OK] frontend/ directory exists
) else (
    echo [ERROR] frontend/ directory missing >> %LOGFILE%
    echo [X] frontend/ directory NOT found
)

if exist "docker-compose.yml" (
    echo [OK] docker-compose.yml exists
) else (
    echo [ERROR] docker-compose.yml missing >> %LOGFILE%
    echo [X] docker-compose.yml NOT found
)
echo.

REM Check 8: Backend files
echo [8/15] Checking backend files...
if exist "backend\requirements.txt" (
    echo [OK] requirements.txt exists
    for /f %%i in ('find /c /v "" ^< backend\requirements.txt') do set REQ_COUNT=%%i
    echo     Found %REQ_COUNT% lines in requirements.txt
) else (
    echo [ERROR] requirements.txt missing >> %LOGFILE%
    echo [X] requirements.txt NOT found
)

if exist "backend\src" (
    echo [OK] backend/src/ exists
) else (
    echo [ERROR] backend/src missing >> %LOGFILE%
    echo [X] backend/src/ NOT found
)
echo.

REM Check 9: Frontend files
echo [9/15] Checking frontend files...
if exist "frontend\package.json" (
    echo [OK] package.json exists
) else (
    echo [ERROR] package.json missing >> %LOGFILE%
    echo [X] package.json NOT found
)

if exist "frontend\src" (
    echo [OK] frontend/src/ exists
) else (
    echo [ERROR] frontend/src missing >> %LOGFILE%
    echo [X] frontend/src/ NOT found
)
echo.

REM Check 10: Environment file
echo [10/15] Checking environment configuration...
if exist ".env" (
    echo [OK] .env file exists
) else (
    echo [WARNING] .env file missing >> %LOGFILE%
    echo [!] .env file NOT found
    if exist ".env.example" (
        echo     Fix: Copy .env.example to .env
        echo     Command: copy .env.example .env
    )
)
echo.

REM Check 11: Virtual environment
echo [11/15] Checking Python virtual environment...
if exist "backend\venv" (
    echo [OK] Virtual environment exists
) else (
    echo [INFO] Virtual environment not created yet >> %LOGFILE%
    echo [!] Virtual environment NOT found
    echo     This is normal if you haven't run installation yet
)
echo.

REM Check 12: Node modules
echo [12/15] Checking Node modules...
if exist "frontend\node_modules" (
    echo [OK] node_modules exists
) else (
    echo [INFO] node_modules not installed yet >> %LOGFILE%
    echo [!] node_modules NOT found
    echo     This is normal if you haven't run npm install yet
)
echo.

REM Check 13: Disk space
echo [13/15] Checking disk space...
for /f "tokens=3" %%a in ('dir /-c ^| find "bytes free"') do set FREE_SPACE=%%a
echo Free disk space: %FREE_SPACE% bytes >> %LOGFILE%
echo [OK] Disk space check complete
echo.

REM Check 14: Network connectivity
echo [14/15] Checking network connectivity...
ping -n 1 google.com >nul 2>&1
if errorlevel 1 (
    echo [ERROR] No internet connection >> %LOGFILE%
    echo [X] Cannot reach internet
    echo     Fix: Check your network connection
) else (
    echo [OK] Internet connection available
)
echo.

REM Check 15: Port availability
echo [15/15] Checking port availability...
netstat -an | find ":3000" >nul
if not errorlevel 1 (
    echo [WARNING] Port 3000 in use >> %LOGFILE%
    echo [!] Port 3000 is already in use
    echo     Fix: Stop the service using port 3000
)

netstat -an | find ":8000" >nul
if not errorlevel 1 (
    echo [WARNING] Port 8000 in use >> %LOGFILE%
    echo [!] Port 8000 is already in use
    echo     Fix: Stop the service using port 8000
)

netstat -an | find ":5432" >nul
if not errorlevel 1 (
    echo [WARNING] Port 5432 in use >> %LOGFILE%
    echo [!] Port 5432 is already in use (PostgreSQL)
)
echo.

echo ================================================================
echo    Diagnostic Summary
echo ================================================================
echo.
echo Full report saved to: %LOGFILE%
echo.
echo Common Issues and Fixes:
echo.
echo 1. Python not found:
echo    - Download from https://www.python.org/downloads/
echo    - Make sure to check "Add Python to PATH" during installation
echo.
echo 2. Node.js not found:
echo    - Download from https://nodejs.org/
echo    - Restart terminal after installation
echo.
echo 3. Docker not running:
echo    - Open Docker Desktop
echo    - Wait for it to start (green icon in system tray)
echo.
echo 4. .env file missing:
echo    - Run: copy .env.example .env
echo.
echo 5. Ports in use:
echo    - Stop conflicting services
echo    - Or change ports in docker-compose.yml
echo.
echo Next Steps:
echo.
echo If all checks passed:
echo   1. Run: install-all-dependencies.bat
echo   2. Wait for installation to complete
echo   3. Run: docker-compose up -d
echo   4. Open: http://localhost:3000
echo.
echo If checks failed:
echo   1. Fix the issues listed above
echo   2. Run this diagnostic again
echo   3. Then proceed with installation
echo.
echo ================================================================
pause
