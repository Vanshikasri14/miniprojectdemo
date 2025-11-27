# 🔧 Troubleshooting Guide

## Quick Diagnostics

Run these scripts to identify and fix issues:

**Windows:**
```cmd
diagnose.bat
fix-common-issues.bat
```

**Linux/Mac:**
```bash
chmod +x diagnose.sh fix-common-issues.sh
./diagnose.sh
./fix-common-issues.sh
```

---

## Common Issues and Solutions

### 1. "Python is not recognized"

**Problem**: Python not found in PATH

**Solution**:
```cmd
# Check if Python is installed
where python

# If not found, download from:
https://www.python.org/downloads/

# During installation, CHECK "Add Python to PATH"

# After installation, restart terminal and verify:
python --version
```

---

### 2. "Node is not recognized"

**Problem**: Node.js not found in PATH

**Solution**:
```cmd
# Check if Node is installed
where node

# If not found, download from:
https://nodejs.org/

# After installation, restart terminal and verify:
node --version
npm --version
```

---

### 3. "Docker is not running"

**Problem**: Docker Desktop not started

**Solution**:
1. Open Docker Desktop application
2. Wait for it to start (green icon in system tray)
3. Verify: `docker ps`

---

### 4. "Permission denied" errors

**Problem**: Insufficient permissions

**Solution (Windows)**:
```cmd
# Run terminal as Administrator
# Right-click Command Prompt → "Run as administrator"
```

**Solution (Linux/Mac)**:
```bash
# Add execute permissions
chmod +x *.sh

# Or use sudo for system-wide installations
sudo apt install python3
```

---

### 5. "Port already in use"

**Problem**: Required ports (3000, 8000, 5432, etc.) are occupied

**Solution (Windows)**:
```cmd
# Find what's using the port
netstat -ano | findstr :3000

# Kill the process (replace PID with actual process ID)
taskkill /PID <PID> /F

# Or change ports in docker-compose.yml
```

**Solution (Linux/Mac)**:
```bash
# Find what's using the port
lsof -i :3000

# Kill the process
kill -9 <PID>
```

---

### 6. "Module not found" errors

**Problem**: Dependencies not installed

**Solution (Backend)**:
```cmd
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

**Solution (Frontend)**:
```cmd
cd frontend
npm install
```

---

### 7. "Cannot connect to Docker daemon"

**Problem**: Docker service not running

**Solution (Windows)**:
1. Start Docker Desktop
2. Wait for initialization
3. Check system tray for green Docker icon

**Solution (Linux)**:
```bash
sudo systemctl start docker
sudo systemctl enable docker
```

---

### 8. "Out of disk space"

**Problem**: Insufficient disk space

**Solution**:
```cmd
# Check available space (need ~20 GB)
# Windows:
dir /-c

# Linux/Mac:
df -h

# Clean up Docker if needed:
docker system prune -a --volumes
```

---

### 9. "Network timeout" during installation

**Problem**: Slow or unstable internet connection

**Solution**:
```cmd
# Retry with increased timeout
pip install -r requirements.txt --timeout 300

# Or use a mirror (China)
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# For npm
npm install --registry=https://registry.npmmirror.com
```

---

### 10. "SSL Certificate" errors

**Problem**: SSL verification issues

**Solution**:
```cmd
# For pip (temporary, not recommended for production)
pip install -r requirements.txt --trusted-host pypi.org --trusted-host files.pythonhosted.org

# For npm
npm config set strict-ssl false
npm install
npm config set strict-ssl true
```

---

### 11. "Virtual environment activation fails"

**Problem**: Cannot activate venv

**Solution (Windows)**:
```cmd
# If using PowerShell, enable script execution
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then activate
backend\venv\Scripts\activate

# Or use Command Prompt instead
backend\venv\Scripts\activate.bat
```

**Solution (Linux/Mac)**:
```bash
source backend/venv/bin/activate
```

---

### 12. "Docker Compose not found"

**Problem**: docker-compose command not available

**Solution**:
```cmd
# Docker Compose v2 (included in Docker Desktop)
docker compose up -d

# If using old version, install:
pip install docker-compose
```

---

### 13. "Ollama model download fails"

**Problem**: Cannot download llama2 model

**Solution**:
```cmd
# Check Ollama is running
ollama list

# If not installed, download from:
https://ollama.ai/download

# Pull model with retry
ollama pull llama2

# Or use Docker:
docker-compose exec ollama ollama pull llama2
```

---

### 14. "Database connection refused"

**Problem**: PostgreSQL not running

**Solution**:
```cmd
# Check if PostgreSQL container is running
docker-compose ps postgres

# Restart PostgreSQL
docker-compose restart postgres

# Check logs
docker-compose logs postgres

# Verify connection
docker-compose exec postgres pg_isready -U automl
```

---

### 15. "Frontend build fails"

**Problem**: TypeScript or build errors

**Solution**:
```cmd
cd frontend

# Clean install
rm -rf node_modules package-lock.json
npm install

# Check for errors
npm run build

# Run type check
npx tsc --noEmit
```

---

## Step-by-Step Debugging

### 1. Run Diagnostics

```cmd
diagnose.bat
```

This will check:
- Python installation
- Node.js installation
- Docker status
- Project structure
- File existence
- Port availability
- Network connectivity

### 2. Fix Common Issues

```cmd
fix-common-issues.bat
```

This will:
- Create missing .env file
- Create necessary directories
- Clean corrupted installations
- Check PATH variables

### 3. Manual Verification

```cmd
# Check Python
python --version
pip --version

# Check Node
node --version
npm --version

# Check Docker
docker --version
docker ps

# Check project files
dir backend
dir frontend
type docker-compose.yml
```

### 4. Test Installation

```cmd
# Test Python packages
cd backend
python -c "import fastapi; print('FastAPI OK')"
python -c "import langchain; print('LangChain OK')"

# Test Node packages
cd frontend
npm list react
npm list typescript
```

### 5. Check Services

```cmd
# Start services
docker-compose up -d

# Check status
docker-compose ps

# Check logs
docker-compose logs

# Test endpoints
curl http://localhost:8000/health
curl http://localhost:3000
```

---

## Getting Help

### 1. Check Logs

```cmd
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend

# Last 100 lines
docker-compose logs --tail=100 backend
```

### 2. Check Service Health

```cmd
# Using Makefile
make health

# Manual checks
curl http://localhost:8000/health
docker-compose exec postgres pg_isready -U automl
docker-compose exec redis redis-cli ping
```

### 3. Restart Services

```cmd
# Restart all
docker-compose restart

# Restart specific service
docker-compose restart backend

# Clean restart
docker-compose down
docker-compose up -d
```

### 4. Clean Installation

```cmd
# Stop everything
docker-compose down -v

# Clean Python
cd backend
rmdir /s /q venv
rmdir /s /q __pycache__

# Clean Node
cd frontend
rmdir /s /q node_modules
del package-lock.json

# Clean Docker
docker system prune -a --volumes

# Start fresh
install-all-dependencies.bat
```

---

## Still Having Issues?

1. **Run diagnostics**: `diagnose.bat`
2. **Check the log file**: `diagnostic-report.txt`
3. **Try manual installation**: See `INSTALLATION_STEPS.md`
4. **Check documentation**: See `README.md`, `RUN_GUIDE.md`
5. **Create an issue**: Include diagnostic report and error messages

---

## Quick Reference

| Issue | Command |
|-------|---------|
| Check system | `diagnose.bat` |
| Fix issues | `fix-common-issues.bat` |
| Install all | `install-all-dependencies.bat` |
| Start platform | `docker-compose up -d` |
| Check status | `docker-compose ps` |
| View logs | `docker-compose logs -f` |
| Restart | `docker-compose restart` |
| Stop | `docker-compose down` |
| Clean start | `docker-compose down -v && docker-compose up -d` |
| Check health | `make health` |

---

**Most issues can be resolved by running the diagnostic and fix scripts!**

```cmd
diagnose.bat
fix-common-issues.bat
```
