# 🔧 Common Errors and Solutions

## How to Share Errors with Me

Please copy the **full error message** including:
- The command you ran
- The complete error output
- Any stack traces

Example:
```
C:\Users\HP\Downloads\MiniProject>python --version
'python' is not recognized as an internal or external command
```

---

## Most Common Errors and Quick Fixes

### 1. "python is not recognized"

**Error:**
```
'python' is not recognized as an internal or external command
```

**Solution:**
```cmd
REM Try python3 instead
python3 --version

REM If that doesn't work, install Python:
REM Download from: https://www.python.org/downloads/
REM During installation, CHECK "Add Python to PATH"
```

---

### 2. "pip is not recognized"

**Error:**
```
'pip' is not recognized as an internal or external command
```

**Solution:**
```cmd
REM Try with python -m
python -m pip --version

REM Or reinstall pip
python -m ensurepip --upgrade
```

---

### 3. "node is not recognized"

**Error:**
```
'node' is not recognized as an internal or external command
```

**Solution:**
```cmd
REM Install Node.js from:
REM https://nodejs.org/

REM After installation, restart terminal and verify:
node --version
npm --version
```

---

### 4. "docker is not recognized"

**Error:**
```
'docker' is not recognized as an internal or external command
```

**Solution:**
```cmd
REM Install Docker Desktop from:
REM https://www.docker.com/products/docker-desktop

REM After installation:
REM 1. Restart computer
REM 2. Open Docker Desktop
REM 3. Wait for it to start
REM 4. Verify:
docker --version
```

---

### 5. "Cannot connect to Docker daemon"

**Error:**
```
error during connect: This error may indicate that the docker daemon is not running
```

**Solution:**
```cmd
REM 1. Open Docker Desktop application
REM 2. Wait for green icon in system tray
REM 3. Try again:
docker ps
```

---

### 6. "Port already in use"

**Error:**
```
Error: bind: address already in use
```

**Solution:**
```cmd
REM Find what's using the port (e.g., 3000)
netstat -ano | findstr :3000

REM Kill the process (replace PID with actual number)
taskkill /PID <PID> /F

REM Or change the port in docker-compose.yml
```

---

### 7. "Permission denied"

**Error:**
```
PermissionError: [Errno 13] Permission denied
```

**Solution:**
```cmd
REM Run Command Prompt as Administrator:
REM 1. Search for "cmd"
REM 2. Right-click "Command Prompt"
REM 3. Select "Run as administrator"
```

---

### 8. "Module not found"

**Error:**
```
ModuleNotFoundError: No module named 'fastapi'
```

**Solution:**
```cmd
REM Make sure virtual environment is activated
cd backend
venv\Scripts\activate

REM Install dependencies
pip install -r requirements.txt
```

---

### 9. "No space left on device"

**Error:**
```
OSError: [Errno 28] No space left on device
```

**Solution:**
```cmd
REM Check disk space (need ~20 GB)
dir /-c

REM Clean up Docker
docker system prune -a --volumes

REM Free up space on C: drive
```

---

### 10. "Network timeout"

**Error:**
```
ReadTimeoutError: HTTPSConnectionPool
```

**Solution:**
```cmd
REM Increase timeout
pip install -r requirements.txt --timeout 300

REM Or use a mirror
pip install -r requirements.txt -i https://pypi.org/simple
```

---

### 11. "SSL Certificate verification failed"

**Error:**
```
SSLError: [SSL: CERTIFICATE_VERIFY_FAILED]
```

**Solution:**
```cmd
REM Temporary fix (not recommended for production)
pip install -r requirements.txt --trusted-host pypi.org --trusted-host files.pythonhosted.org
```

---

### 12. "Access is denied"

**Error:**
```
Access is denied
```

**Solution:**
```cmd
REM Close any programs using the files
REM Run as Administrator
REM Or check antivirus isn't blocking
```

---

### 13. "docker-compose: command not found"

**Error:**
```
'docker-compose' is not recognized
```

**Solution:**
```cmd
REM Docker Compose v2 (new syntax)
docker compose up -d

REM Or install docker-compose
pip install docker-compose
```

---

### 14. "Cannot find module 'vite'"

**Error:**
```
Error: Cannot find module 'vite'
```

**Solution:**
```cmd
cd frontend

REM Clean install
rmdir /s /q node_modules
del package-lock.json
npm install
```

---

### 15. "EADDRINUSE: address already in use"

**Error:**
```
Error: listen EADDRINUSE: address already in use :::3000
```

**Solution:**
```cmd
REM Find and kill process using port 3000
netstat -ano | findstr :3000
taskkill /PID <PID> /F
```

---

## Quick Diagnostic Commands

Run these to check your system:

```cmd
REM Check Python
python --version
pip --version

REM Check Node
node --version
npm --version

REM Check Docker
docker --version
docker ps

REM Check ports
netstat -ano | findstr :3000
netstat -ano | findstr :8000
netstat -ano | findstr :5432

REM Check disk space
dir /-c

REM Check network
ping google.com
```

---

## Step-by-Step Error Resolution

### Step 1: Run Diagnostics
```cmd
diagnose.bat
```

### Step 2: Check the Log
```cmd
type diagnostic-report.txt
```

### Step 3: Fix Common Issues
```cmd
fix-common-issues.bat
```

### Step 4: Try Again
```cmd
install-all-dependencies.bat
```

---

## Still Getting Errors?

### Option 1: Share the Error

Copy the **complete error message** and share it. Include:
- The command you ran
- The full error output
- Your operating system
- What you were trying to do

### Option 2: Try Docker Approach

If manual installation is causing issues, use Docker:

```cmd
REM 1. Install Docker Desktop
REM    https://www.docker.com/products/docker-desktop

REM 2. Restart computer

REM 3. Run:
docker-compose up -d
```

Docker handles everything automatically!

---

## Error Message Template

When sharing errors, use this format:

```
**What I was trying to do:**
[e.g., Install Python dependencies]

**Command I ran:**
[e.g., pip install -r requirements.txt]

**Error message:**
[Paste the complete error here]

**My system:**
- OS: Windows 11
- Python version: 3.10.5
- Node version: 20.0.0
```

---

## Quick Fixes Checklist

- [ ] Restart terminal
- [ ] Run as Administrator
- [ ] Check internet connection
- [ ] Check disk space (need 20 GB)
- [ ] Close conflicting programs
- [ ] Restart Docker Desktop
- [ ] Clear browser cache
- [ ] Disable antivirus temporarily
- [ ] Check firewall settings
- [ ] Update Windows

---

**Please share the specific error you're seeing, and I'll provide the exact solution!** 🔧
