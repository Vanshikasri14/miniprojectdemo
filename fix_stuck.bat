@echo off
REM Quick fix for stuck workflow

echo ========================================
echo   QUICK FIX FOR STUCK WORKFLOW
echo ========================================
echo.

echo Step 1: Restarting Ollama...
docker-compose restart ollama
timeout /t 10 /nobreak > nul

echo.
echo Step 2: Testing Ollama...
curl -s http://localhost:11434/api/tags > nul
if %errorlevel% equ 0 (
    echo [OK] Ollama is responding
) else (
    echo [ERROR] Ollama is not responding
    echo Trying to pull Mistral model...
    docker exec -it automl-ollama ollama pull mistral
)

echo.
echo Step 3: Restarting Backend...
docker-compose restart backend
timeout /t 5 /nobreak > nul

echo.
echo Step 4: Checking services...
docker-compose ps

echo.
echo ========================================
echo   FIX COMPLETE
echo ========================================
echo.
echo Try creating a new run now:
echo   1. Go to http://localhost:3000
echo   2. Click "New Run"
echo   3. Enter any problem statement
echo   4. Watch it progress through all agents
echo.
echo If still stuck, run: python fix_stuck_workflow.py
echo.
pause
