# 📥 Step-by-Step Installation Guide

## What You Need to Do

Since I cannot execute commands on your system, here's exactly what you need to do to download and install everything:

---

## ✅ Step 1: Check System Requirements (1 minute)

Run the check script:

**Windows:**
```cmd
check-and-install.bat
```

**Linux/Mac:**
```bash
chmod +x check-and-install.sh
./check-and-install.sh
```

This will tell you what's missing.

---

## ✅ Step 2: Install Missing Prerequisites

### If Python is Missing:
- **Windows**: Download from https://www.python.org/downloads/
- **Linux**: `sudo apt install python3.10 python3-pip python3-venv`
- **Mac**: `brew install python@3.10`

### If Node.js is Missing:
- **Windows**: Download from https://nodejs.org/
- **Linux**: `curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash - && sudo apt install -y nodejs`
- **Mac**: `brew install node`

### If Docker is Missing (Optional but Recommended):
- **Windows/Mac**: Download Docker Desktop from https://www.docker.com/products/docker-desktop
- **Linux**: `curl -fsSL https://get.docker.com | sh`

---

## ✅ Step 3: Run Automated Installation (15-20 minutes)

Once prerequisites are installed, run:

**Windows:**
```cmd
install-all-dependencies.bat
```

**Linux/Mac:**
```bash
chmod +x install-all-dependencies.sh
./install-all-dependencies.sh
```

This will:
1. ✅ Create Python virtual environment
2. ✅ Install 60+ Python packages (~2 GB)
3. ✅ Install 30+ npm packages (~500 MB)
4. ✅ Pull Docker images (~1.7 GB)
5. ✅ Download Ollama model (~3.8 GB)
6. ✅ Create configuration files

**Total Time**: 15-20 minutes (depending on internet speed)
**Total Download**: ~8 GB

---

## ✅ Step 4: Start the Platform (2 minutes)

After installation completes:

**Option A: Using Makefile (Recommended)**
```bash
make start
```

**Option B: Using Docker Compose**
```bash
docker-compose up -d
```

**Option C: Using Start Script**

Windows:
```cmd
start-platform.bat
```

Linux/Mac:
```bash
./start-platform.sh
```

---

## ✅ Step 5: Verify Everything is Running (1 minute)

Check service health:
```bash
make health
```

Or manually check:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000/health
- API Docs: http://localhost:8000/docs

---

## ✅ Step 6: Create Your First ML Run (2 minutes)

1. Open http://localhost:3000
2. Click "New Run"
3. Enter: "Predict customer churn based on usage patterns"
4. Click "Create Run"
5. Watch the 8 agents work in real-time!

---

## 🔧 Manual Installation (If Automated Script Fails)

### Backend:

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies (this will download ~2 GB)
pip install -r requirements.txt

# This installs 60+ packages including:
# - fastapi, uvicorn, pydantic
# - langchain, langgraph, ollama
# - pandas, numpy, scikit-learn
# - xgboost, lightgbm, autogluon
# - And 50+ more packages
```

### Frontend:

```bash
# Navigate to frontend
cd frontend

# Install dependencies (this will download ~500 MB)
npm install

# This installs 30+ packages including:
# - react, react-dom, react-router-dom
# - typescript, vite
# - tailwindcss, @tanstack/react-query
# - And 25+ more packages
```

### Docker Images:

```bash
# Pull all images (this will download ~1.7 GB)
docker pull postgres:15
docker pull redis:7
docker pull minio/minio
docker pull ollama/ollama
docker pull prom/prometheus
docker pull grafana/grafana
```

### Ollama Model:

```bash
# Pull llama2 model (this will download ~3.8 GB)
ollama pull llama2

# Or if using Docker:
docker-compose exec ollama ollama pull llama2
```

---

## 📊 Download Progress Tracking

You can monitor downloads:

### Python packages:
```bash
pip install -r requirements.txt --verbose
```

### npm packages:
```bash
npm install --verbose
```

### Docker images:
```bash
docker pull postgres:15 --progress=plain
```

---

## ⚠️ Troubleshooting

### Slow Downloads?

**Python packages:**
```bash
# Use a mirror
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

**npm packages:**
```bash
# Use a mirror
npm install --registry=https://registry.npmmirror.com
```

### Out of Disk Space?

Check available space:
```bash
# Windows
dir /-c

# Linux/Mac
df -h
```

You need at least 20 GB free.

### Network Errors?

Retry the installation:
```bash
# Python
pip install -r requirements.txt --retries 5

# npm
npm install --retry 5
```

---

## 📦 What Gets Downloaded

### Backend (requirements.txt) - ~2 GB

**Core Frameworks:**
- fastapi==0.109.0
- uvicorn[standard]==0.27.0
- pydantic==2.5.3

**LLM & Agents:**
- langchain==0.1.4
- langgraph==0.0.20
- ollama==0.1.6

**ML Libraries:**
- pandas==2.1.4
- scikit-learn==1.4.0
- xgboost==2.0.3
- lightgbm==4.2.0
- autogluon.tabular==1.0.0

**And 50+ more packages...**

### Frontend (package.json) - ~500 MB

**Core:**
- react ^18.2.0
- react-dom ^18.2.0
- typescript ^5.3.3

**Build Tools:**
- vite ^5.0.11
- @vitejs/plugin-react ^4.2.1

**UI Libraries:**
- tailwindcss ^3.4.1
- @tanstack/react-query ^5.17.19

**And 25+ more packages...**

### Docker Images - ~1.7 GB

- postgres:15 (~350 MB)
- redis:7 (~120 MB)
- minio/minio (~200 MB)
- ollama/ollama (~500 MB)
- prom/prometheus (~200 MB)
- grafana/grafana (~300 MB)

### Ollama Model - ~3.8 GB

- llama2 (3.8 GB)

---

## ✅ Verification Checklist

After installation, verify:

- [ ] Python packages installed: `pip list | wc -l` (should show 60+)
- [ ] npm packages installed: `npm list --depth=0 | wc -l` (should show 30+)
- [ ] Docker images pulled: `docker images` (should show 6 images)
- [ ] Ollama model downloaded: `ollama list` (should show llama2)
- [ ] Services running: `docker-compose ps` (should show 8 services)
- [ ] Backend healthy: `curl http://localhost:8000/health`
- [ ] Frontend accessible: `curl http://localhost:3000`

---

## 🎉 Success!

Once everything is installed and running:

1. ✅ All 90+ dependencies downloaded
2. ✅ All Docker images pulled
3. ✅ Ollama model ready
4. ✅ Services running
5. ✅ Platform accessible

**You're ready to create ML models!** 🚀

---

## 📞 Need Help?

If you encounter issues:

1. Check logs: `docker-compose logs -f`
2. Check service status: `docker-compose ps`
3. Restart services: `docker-compose restart`
4. Clean start: `docker-compose down -v && docker-compose up -d`

---

**Total Time**: 20-30 minutes
**Total Download**: ~8 GB
**Total Disk Space**: ~20 GB

**Let's get started!** 🎯
