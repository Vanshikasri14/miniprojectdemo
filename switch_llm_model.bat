@echo off
echo ========================================
echo LLM Model Switcher for AutoML Platform
echo ========================================
echo.
echo Current model: TinyLlama (1.1B)
echo.
echo Available models:
echo 1. Llama 3.2 3B (RECOMMENDED) - Best balance
echo 2. Phi-3 Mini - Best for code
echo 3. Mistral 7B Q4 - Highest accuracy
echo 4. Gemma 2B - Lightweight
echo 5. Keep TinyLlama
echo.
set /p choice="Enter your choice (1-5): "

if "%choice%"=="1" (
    set MODEL=llama3.2:3b
    set NAME=Llama 3.2 3B
) else if "%choice%"=="2" (
    set MODEL=phi3:mini
    set NAME=Phi-3 Mini
) else if "%choice%"=="3" (
    set MODEL=mistral:7b-instruct-q4_0
    set NAME=Mistral 7B Q4
) else if "%choice%"=="4" (
    set MODEL=gemma:2b
    set NAME=Gemma 2B
) else if "%choice%"=="5" (
    set MODEL=tinyllama
    set NAME=TinyLlama
    echo Keeping current model.
    pause
    exit /b 0
) else (
    echo Invalid choice!
    pause
    exit /b 1
)

echo.
echo ========================================
echo Switching to %NAME%
echo ========================================
echo.

echo Step 1: Pulling model from Ollama...
docker-compose exec -T ollama ollama pull %MODEL%
if errorlevel 1 (
    echo ERROR: Failed to pull model!
    pause
    exit /b 1
)

echo.
echo Step 2: Updating .env file...
powershell -Command "(Get-Content .env) -replace 'OLLAMA_MODEL=.*', 'OLLAMA_MODEL=%MODEL%' | Set-Content .env"

echo.
echo Step 3: Restarting backend...
docker-compose restart backend

echo.
echo Step 4: Waiting for backend to start...
timeout /t 10 /nobreak

echo.
echo ========================================
echo SUCCESS! Model switched to %NAME%
echo ========================================
echo.
echo Next steps:
echo 1. Test with: python test_platform_via_api.py
echo 2. Monitor memory: docker stats
echo 3. Check logs: docker-compose logs backend -f
echo.
pause
