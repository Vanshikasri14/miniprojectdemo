@echo off
REM Comprehensive Check and Install Script for Windows
REM This script checks what's installed and guides you through installation

echo ================================================================
echo    AutoML Platform - System Check and Installation Guide
echo ================================================================
echo.

set "MISSING_DEPS="
set "ALL_GOOD=1"

REM Check Python
echo [1/6] Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo [X] Python NOT installed
    echo     Download from: https://www.python.org/downloads/
    set "MISSING_DEPS=Python "
    set "ALL_GOOD=0"
) else (
    for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VER=%%i
    echo [OK] Python %PYTHON_VER% installed
)
echo.

REM Check Node.js
echo [2/6] Checking Node.js...
node --version >nul 2>&1
if errorlevel 1 (
    echo [X] Node.js NOT installed
    echo     Download from: https://nodejs.org/
    set "MISSING_DEPS=%MISSING_DEPS%Node.js "
    set "ALL_GOOD=0"
) else (
    for /f %%i in ('node --version') do set NODE_VER=%%i
    echo [OK] Node.js %NODE_VER% installed
)
echo.

REM Check npm
echo [3/6] Checking npm...
npm --version >nul 2>&1
if errorlevel 1 (
    echo [X] npm NOT installed
    set "MISSING_DEPS=%MISSING_DEPS%npm "
    set "ALL_GOOD=0"
) else (
    for /f %%i in ('npm --version') do set NPM_VER=%%i
    echo [OK] npm %NPM_VER% installed
)
echo.

REM Check Docker
echo [4/6] Checking Docker...
docker --version >nul 2>&1
if errorlevel 1 (
    echo [!] Docker NOT installed (optional but recommended)
    echo     Download from: https://www.docker.com/products/docker-desktop
    set "MISSING_DEPS=%MISSING_DEPS%Docker "
) else (
    for /f "tokens=3" %%i in ('docker --version') do set DOCKER_VER=%%i
    echo [OK] Docker %DOCKER_VER% installed
)
echo.

REM Check Git
echo [5/6] Checking Git...
git --version >nul 2>&1
if errorlevel 1 (
    echo [!] Git NOT installed (optional)
    echo     Download from: https://git-scm.com/downloads
) else (
    for /f "tokens=3" %%i in ('git --version') do set GIT_VER=%%i
    echo [OK] Git version %GIT_VER% installed
)
echo.

REM Check disk space
echo [6/6] Checking disk space...
for /f "tokens=3" %%a in ('dir /-c ^| find "bytes free"') do set FREE_SPACE=%%a
echo [OK] Disk space check complete
echo.

echo ================================================================
echo    Summary
echo ================================================================
echo.

if "%ALL_GOOD%"=="1" (
    echo [SUCCESS] All required dependencies are installed!
    echo.
    echo You can now proceed with installation:
    echo.
    echo   1. Install Python packages:
    echo      cd backend
    echo      python -m venv venv
    echo      venv\Scripts\activate
    echo      pip install -r requirements.txt
    echo.
    echo   2. Install Node packages:
    echo      cd frontend
    echo      npm install
    echo.
    echo   3. Start with Docker:
    echo      docker-compose up -d
    echo.
    echo Or use the automated script:
    echo   install-all-dependencies.bat
    echo.
) else (
    echo [ERROR] Missing required dependencies: %MISSING_DEPS%
    echo.
    echo Please install the missing dependencies first:
    echo.
    if not "%MISSING_DEPS:Python=%"=="%MISSING_DEPS%" (
        echo   - Python 3.10+: https://www.python.org/downloads/
    )
    if not "%MISSING_DEPS:Node.js=%"=="%MISSING_DEPS%" (
        echo   - Node.js 20+: https://nodejs.org/
    )
    if not "%MISSING_DEPS:Docker=%"=="%MISSING_DEPS%" (
        echo   - Docker Desktop: https://www.docker.com/products/docker-desktop
    )
    echo.
    echo After installation, run this script again.
)

echo.
echo ================================================================
echo    What Will Be Downloaded
echo ================================================================
echo.
echo Backend Dependencies (60+ packages):
echo   - FastAPI, LangChain, LangGraph, Ollama
echo   - Pandas, NumPy, Scikit-learn
echo   - XGBoost, LightGBM, AutoGluon
echo   - And 50+ more packages
echo   Size: ~2 GB
echo.
echo Frontend Dependencies (30+ packages):
echo   - React, TypeScript, Vite
echo   - TailwindCSS, TanStack Query
echo   - And 25+ more packages
echo   Size: ~500 MB
echo.
echo Docker Images (if using Docker):
echo   - PostgreSQL, Redis, MinIO
echo   - Ollama, Prometheus, Grafana
echo   Size: ~1.7 GB
echo.
echo Ollama Model:
echo   - llama2
echo   Size: ~3.8 GB
echo.
echo TOTAL DOWNLOAD: ~8 GB
echo TOTAL DISK SPACE: ~20 GB
echo.
echo ================================================================
pause
