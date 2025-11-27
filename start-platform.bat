@echo off
echo 🚀 Starting AutoML Platform...
echo ================================

REM Create .env file if it doesn't exist
if not exist .env (
    echo 📝 Creating .env file from .env.example...
    copy .env.example .env
)

REM Check if Docker is running
docker info >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker is not running. Please start Docker Desktop first.
    pause
    exit /b 1
)

echo ✅ Docker is running

REM Stop any existing containers
echo 🛑 Stopping existing containers...
docker-compose down

REM Start all services
echo 🐳 Starting all services with Docker Compose...
docker-compose up -d

REM Wait for services to be ready
echo ⏳ Waiting for services to be ready...
timeout /t 15 /nobreak >nul

echo.
echo 🎉 AutoML Platform is starting!
echo ================================
echo.
echo 📊 Service URLs:
echo   Frontend:    http://localhost:3000
echo   Backend API: http://localhost:8000
echo   API Docs:    http://localhost:8000/docs
echo   MinIO:       http://localhost:9001 (admin/minioadmin)
echo   Prometheus:  http://localhost:9090
echo   Grafana:     http://localhost:3001 (admin/admin)
echo.
echo 📝 View logs:
echo   All services: docker-compose logs -f
echo   Backend only: docker-compose logs -f backend
echo   Frontend only: docker-compose logs -f frontend
echo.
echo 🛑 Stop platform:
echo   docker-compose down
echo.
echo ⏳ Services may take 1-2 minutes to fully start...
echo    Check status: docker-compose ps
echo.
pause
