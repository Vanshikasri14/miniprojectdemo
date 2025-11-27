# 🚀 Running AutoML Platform Without Docker

## Prerequisites

- Python 3.10+
- Node.js 20+
- PostgreSQL 15+
- Redis 7+
- Git

## Step 1: Install Dependencies

### Windows

#### Install Python
```powershell
# Download from python.org or use winget
winget install Python.Python.3.10
```

#### Install Node.js
```powershell
# Download from nodejs.org or use winget
winget install OpenJS.NodeJS
```

#### Install PostgreSQL
```powershell
# Download from postgresql.org or use winget
winget install PostgreSQL.PostgreSQL
```

#### Install Redis
```powershell
# Download from redis.io or use Memurai (Redis for Windows)
winget install Memurai.Memurai-Developer
```

### Linux (Ubuntu/Debian)

```bash
# Update package list
sudo apt update

# Install Python
sudo apt install python3.10 python3-pip python3-venv

# Install Node.js
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install -y nodejs

# Install PostgreSQL
sudo apt install postgresql postgresql-contrib

# Install Redis
sudo apt install redis-server
```

### macOS

```bash
# Install Homebrew if not installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install dependencies
brew install python@3.10
brew install node
brew install postgresql@15
brew install redis
```

## Step 2: Setup Database

### PostgreSQL

```bash
# Start PostgreSQL service
# Windows: Start from Services app
# Linux: sudo systemctl start postgresql
# Mac: brew services start postgresql

# Create database and user
psql -U postgres
```

```sql
CREATE USER automl WITH PASSWORD 'automl';
CREATE DATABASE automl OWNER automl;
GRANT ALL PRIVILEGES ON DATABASE automl TO automl;
\q
```

### Redis

```bash
# Start Redis
# Windows: Start Memurai from Services
# Linux: sudo systemctl start redis
# Mac: brew services start redis

# Test connection
redis-cli ping
# Should return: PONG
```

## Step 3: Setup Backend

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp ../.env.example .env

# Edit .env file with your settings
# Update DATABASE_URL, REDIS_URL, etc.

# Run database migrations
alembic upgrade head

# Start backend server
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: http://localhost:8000

## Step 4: Setup Frontend

Open a new terminal:

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Create .env file
echo "VITE_API_URL=http://localhost:8000" > .env.local

# Start development server
npm run dev
```

Frontend will be available at: http://localhost:5173

## Step 5: Setup Ollama (LLM)

### Install Ollama

#### Windows/Mac/Linux
Download from: https://ollama.ai/download

Or use package managers:
```bash
# Linux
curl https://ollama.ai/install.sh | sh

# Mac
brew install ollama

# Windows
# Download installer from ollama.ai
```

### Start Ollama and Pull Model

```bash
# Start Ollama service
ollama serve

# In another terminal, pull the model
ollama pull llama2

# Verify
ollama list
```

Ollama will be available at: http://localhost:11434

## Step 6: Setup MinIO (Optional - for local storage)

### Install MinIO

```bash
# Windows
# Download from min.io/download

# Linux
wget https://dl.min.io/server/minio/release/linux-amd64/minio
chmod +x minio
sudo mv minio /usr/local/bin/

# Mac
brew install minio/stable/minio
```

### Start MinIO

```bash
# Create data directory
mkdir -p ~/minio/data

# Start MinIO server
minio server ~/minio/data --console-address ":9001"
```

MinIO will be available at:
- API: http://localhost:9000
- Console: http://localhost:9001
- Default credentials: minioadmin / minioadmin

### Create Bucket

```bash
# Install MinIO client
# Windows: Download from min.io
# Linux/Mac:
wget https://dl.min.io/client/mc/release/linux-amd64/mc
chmod +x mc
sudo mv mc /usr/local/bin/

# Configure
mc alias set local http://localhost:9000 minioadmin minioadmin

# Create bucket
mc mb local/automl-artifacts
```

## Environment Variables

Create `.env` file in backend directory:

```env
# Application
APP_ENV=development
APP_DEBUG=true
LOG_LEVEL=INFO

# API
API_HOST=0.0.0.0
API_PORT=8000

# Database
DATABASE_URL=postgresql://automl:automl@localhost:5432/automl

# Redis
REDIS_URL=redis://localhost:6379/0

# Storage
STORAGE_TYPE=minio
STORAGE_ENDPOINT=localhost:9000
STORAGE_ACCESS_KEY=minioadmin
STORAGE_SECRET_KEY=minioadmin
STORAGE_BUCKET=automl-artifacts
STORAGE_SECURE=false

# LLM
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2
OLLAMA_TEMPERATURE=0.7

# External APIs (optional)
KAGGLE_USERNAME=your_username
KAGGLE_KEY=your_api_key
HUGGINGFACE_TOKEN=your_token
```

## Running the Platform

### Terminal 1: Backend
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

### Terminal 2: Frontend
```bash
cd frontend
npm run dev
```

### Terminal 3: Ollama (if not running as service)
```bash
ollama serve
```

### Terminal 4: MinIO (if not running as service)
```bash
minio server ~/minio/data --console-address ":9001"
```

### Terminal 5: Redis (if not running as service)
```bash
redis-server
```

## Verify Everything is Running

```bash
# Check backend
curl http://localhost:8000/health

# Check frontend
curl http://localhost:5173

# Check Ollama
curl http://localhost:11434/api/tags

# Check MinIO
curl http://localhost:9000/minio/health/live

# Check Redis
redis-cli ping

# Check PostgreSQL
psql -U automl -d automl -c "SELECT 1;"
```

## Access the Platform

Open your browser and navigate to:
- **Frontend**: http://localhost:5173
- **Backend API Docs**: http://localhost:8000/docs
- **MinIO Console**: http://localhost:9001

## Troubleshooting

### Port Already in Use

```bash
# Find process using port (Windows)
netstat -ano | findstr :8000

# Find process using port (Linux/Mac)
lsof -i :8000

# Kill process
# Windows: taskkill /PID <pid> /F
# Linux/Mac: kill -9 <pid>
```

### Database Connection Error

```bash
# Check PostgreSQL is running
# Windows: Check Services app
# Linux: sudo systemctl status postgresql
# Mac: brew services list

# Test connection
psql -U automl -d automl

# Check credentials in .env file
```

### Ollama Model Not Found

```bash
# List available models
ollama list

# Pull model if missing
ollama pull llama2

# Check Ollama is running
curl http://localhost:11434/api/tags
```

### Module Not Found Errors

```bash
# Backend
cd backend
pip install -r requirements.txt

# Frontend
cd frontend
npm install
```

## Development Tips

### Auto-reload

Both backend and frontend support hot reload:
- Backend: Changes to .py files trigger reload
- Frontend: Changes to .tsx files trigger rebuild

### Running Tests

```bash
# Backend tests
cd backend
pytest tests/ -v

# Frontend tests
cd frontend
npm test
```

### Database Migrations

```bash
cd backend
# Create migration
alembic revision --autogenerate -m "description"

# Apply migration
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Stopping the Platform

Press `Ctrl+C` in each terminal to stop the services.

## Summary

You now have the AutoML platform running locally without Docker! 🎉

**Services Running**:
- ✅ Backend API (Port 8000)
- ✅ Frontend (Port 5173)
- ✅ PostgreSQL (Port 5432)
- ✅ Redis (Port 6379)
- ✅ Ollama (Port 11434)
- ✅ MinIO (Ports 9000, 9001)

**Next Steps**:
1. Open http://localhost:5173
2. Create a new ML run
3. Watch the 8 agents work in real-time!
