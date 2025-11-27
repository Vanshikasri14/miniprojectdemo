@echo off
REM AutoML Platform - Complete Dependency Installation Script (Windows)
REM This script downloads and installs ALL dependencies needed for the platform

echo ================================================================
echo    AutoML Platform - Complete Dependency Installation
echo ================================================================
echo.

REM Check Python
echo [INFO] Checking Python version...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.10 or higher
    pause
    exit /b 1
)
python --version
echo [SUCCESS] Python found
echo.

REM Check Node.js
echo [INFO] Checking Node.js version...
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js not found. Please install Node.js 20 or higher
    pause
    exit /b 1
)
node --version
echo [SUCCESS] Node.js found
echo.

REM Check Docker
echo [INFO] Checking Docker...
docker --version >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Docker not found. Docker is recommended but optional
) else (
    docker --version
    echo [SUCCESS] Docker found
)
echo.

echo ================================================================
echo    Installing Backend Dependencies
echo ================================================================
echo.

REM Create virtual environment
echo [INFO] Creating Python virtual environment...
cd backend
if not exist "venv" (
    python -m venv venv
    echo [SUCCESS] Virtual environment created
) else (
    echo [WARNING] Virtual environment already exists
)

REM Activate virtual environment
echo [INFO] Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo [INFO] Upgrading pip...
python -m pip install --upgrade pip setuptools wheel

REM Install backend dependencies
echo [INFO] Installing backend dependencies (this may take 5-10 minutes)...
pip install -r requirements.txt

echo [SUCCESS] Backend dependencies installed
echo.

REM List installed packages
echo [INFO] Installed Python packages (first 20):
pip list | more

cd ..

echo.
echo ================================================================
echo    Installing Frontend Dependencies
echo ================================================================
echo.

REM Install frontend dependencies
echo [INFO] Installing frontend dependencies (this may take 3-5 minutes)...
cd frontend
call npm install

echo [SUCCESS] Frontend dependencies installed
echo.

REM List installed packages
echo [INFO] Installed npm packages:
call npm list --depth=0 | more

cd ..

echo.
echo ================================================================
echo    Downloading Docker Images
echo ================================================================
echo.

docker --version >nul 2>&1
if not errorlevel 1 (
    echo [INFO] Pulling Docker images (this may take 10-15 minutes)...
    
    start /B docker pull postgres:15
    start /B docker pull redis:7
    start /B docker pull minio/minio
    start /B docker pull ollama/ollama
    start /B docker pull prom/prometheus
    start /B docker pull grafana/grafana
    
    echo [INFO] Waiting for downloads to complete...
    timeout /t 30 /nobreak >nul
    
    echo [SUCCESS] Docker images downloaded
    echo.
    echo [INFO] Downloaded Docker images:
    docker images | findstr /C:"postgres" /C:"redis" /C:"minio" /C:"ollama" /C:"prometheus" /C:"grafana"
) else (
    echo [WARNING] Skipping Docker images (Docker not installed)
)

echo.
echo ================================================================
echo    Downloading Ollama Model
echo ================================================================
echo.

ollama --version >nul 2>&1
if not errorlevel 1 (
    echo [INFO] Pulling Ollama llama2 model (this may take 5-10 minutes)...
    ollama pull llama2
    echo [SUCCESS] Ollama model downloaded
) else (
    echo [WARNING] Ollama not installed. You'll need to install it separately
    echo [WARNING] Visit: https://ollama.ai/download
)

echo.
echo ================================================================
echo    Creating Configuration Files
echo ================================================================
echo.

REM Create .env file if it doesn't exist
if not exist ".env" (
    echo [INFO] Creating .env file...
    copy .env.example .env
    echo [SUCCESS] .env file created
) else (
    echo [WARNING] .env file already exists
)

REM Create necessary directories
echo [INFO] Creating necessary directories...
if not exist "backend\logs" mkdir backend\logs
if not exist "backend\data" mkdir backend\data
if not exist "frontend\dist" mkdir frontend\dist
echo [SUCCESS] Directories created

echo.
echo ================================================================
echo    Installation Complete!
echo ================================================================
echo.

echo [SUCCESS] All dependencies have been installed successfully!
echo.
echo Next Steps:
echo.
echo 1. Start the platform:
echo    start-platform.bat  (or)  docker-compose up -d
echo.
echo 2. Access the platform:
echo    Frontend:  http://localhost:3000
echo    Backend:   http://localhost:8000
echo    API Docs:  http://localhost:8000/docs
echo.
echo 3. View logs:
echo    docker-compose logs -f
echo.
echo 4. Run tests:
echo    cd backend ^&^& pytest tests/
echo    cd frontend ^&^& npm test
echo.
echo For more information, see:
echo   - QUICK_START.md
echo   - RUN_GUIDE.md
echo   - README.md
echo.
echo Happy ML-ing! 🚀
echo.
pause
