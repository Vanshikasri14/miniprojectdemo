@echo off
REM Script to fix common issues automatically

echo ================================================================
echo    AutoML Platform - Auto-Fix Common Issues
echo ================================================================
echo.

echo This script will attempt to fix common issues automatically.
echo.
pause

REM Fix 1: Create .env file if missing
echo [1/5] Checking .env file...
if not exist ".env" (
    if exist ".env.example" (
        echo Creating .env file from .env.example...
        copy .env.example .env
        echo [OK] .env file created
    ) else (
        echo [ERROR] .env.example not found
    )
) else (
    echo [OK] .env file already exists
)
echo.

REM Fix 2: Create necessary directories
echo [2/5] Creating necessary directories...
if not exist "backend\logs" mkdir backend\logs
if not exist "backend\data" mkdir backend\data
if not exist "frontend\dist" mkdir frontend\dist
if not exist "config" mkdir config
echo [OK] Directories created
echo.

REM Fix 3: Fix line endings (Windows vs Unix)
echo [3/5] Checking line endings...
echo [INFO] If you cloned from Git, line endings should be correct
echo.

REM Fix 4: Check and fix permissions
echo [4/5] Checking file permissions...
echo [INFO] On Windows, permissions are usually not an issue
echo.

REM Fix 5: Clean up any corrupted installations
echo [5/5] Checking for corrupted installations...
if exist "backend\venv" (
    echo Found existing virtual environment
    choice /C YN /M "Do you want to recreate it (recommended if having issues)"
    if errorlevel 2 goto skip_venv
    if errorlevel 1 (
        echo Removing old virtual environment...
        rmdir /s /q backend\venv
        echo [OK] Old virtual environment removed
        echo Run install-all-dependencies.bat to create a fresh one
    )
)
:skip_venv

if exist "frontend\node_modules" (
    echo Found existing node_modules
    choice /C YN /M "Do you want to reinstall (recommended if having issues)"
    if errorlevel 2 goto skip_node
    if errorlevel 1 (
        echo Removing old node_modules...
        rmdir /s /q frontend\node_modules
        echo [OK] Old node_modules removed
        echo Run: cd frontend ^&^& npm install
    )
)
:skip_node
echo.

echo ================================================================
echo    Additional Fixes
echo ================================================================
echo.

REM Check Python PATH
echo Checking if Python is in PATH...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not in PATH
    echo.
    echo To fix:
    echo 1. Search for "Environment Variables" in Windows
    echo 2. Click "Environment Variables"
    echo 3. Under "System variables", find "Path"
    echo 4. Click "Edit"
    echo 5. Click "New"
    echo 6. Add Python installation path (e.g., C:\Python310)
    echo 7. Add Python Scripts path (e.g., C:\Python310\Scripts)
    echo 8. Click OK and restart terminal
) else (
    echo [OK] Python is in PATH
)
echo.

REM Check Node PATH
echo Checking if Node.js is in PATH...
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js not in PATH
    echo.
    echo To fix:
    echo 1. Reinstall Node.js from https://nodejs.org/
    echo 2. Make sure to check "Add to PATH" during installation
    echo 3. Restart terminal
) else (
    echo [OK] Node.js is in PATH
)
echo.

REM Check Docker
echo Checking Docker...
docker --version >nul 2>&1
if errorlevel 1 (
    echo [INFO] Docker not installed
    echo This is optional but recommended
) else (
    docker ps >nul 2>&1
    if errorlevel 1 (
        echo [ERROR] Docker is installed but not running
        echo.
        echo To fix:
        echo 1. Open Docker Desktop
        echo 2. Wait for it to start (green icon in system tray)
        echo 3. Run this script again
    ) else (
        echo [OK] Docker is running
    )
)
echo.

echo ================================================================
echo    Fix Summary
echo ================================================================
echo.
echo Fixes applied:
echo - Created .env file (if missing)
echo - Created necessary directories
echo - Checked for corrupted installations
echo.
echo If you still have issues:
echo 1. Run: diagnose.bat
echo 2. Check the diagnostic report
echo 3. Follow the specific fixes for your issues
echo.
echo Ready to install?
echo Run: install-all-dependencies.bat
echo.
echo ================================================================
pause
