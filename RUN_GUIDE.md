# 🚀 How to Run the AutoML Platform

## Prerequisites

Before running the platform, ensure you have:

- ✅ **Docker Desktop** installed and running
- ✅ **Docker Compose** (included with Docker Desktop)
- ✅ At least **8GB RAM** available for Docker
- ✅ At least **20GB disk space**

## Quick Start (Recommended)

### Windows
```cmd
start-platform.bat
```

### Linux/Mac
```bash
chmod +x start-platform.sh
./start-platform.sh
```

## Manual Start

If you prefer to start manually:

```bash
# 1. Create .env file
cp .env.example .env

# 2. Start all services
docker-compose up -d

# 3. Check status
docker-compose ps

# 4. View logs
docker-compose logs -f
```

## What Gets Started

The platform starts **9 services**:

1. **Backend API** (FastAPI) - Port 8000
2. **Frontend** (React) - Port 3000
3. **PostgreSQL** (Database) - Port 5432
4. **Redis** (Cache) - Port 6379
5. **MinIO** (Storage) - Ports 9000, 9001
6. **Ollama** (LLM) - Port 11434
7. **Prometheus** (Metrics) - Port 9090
8. **Grafana** (Monitoring) - Port 3001

## Access the Platform

Once all services are running (wait 1-2 minutes):

### Main Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

### Admin Interfaces
- **MinIO Console**: http://localhost:9001
  - Username: `minioadmin`
  - Password: `minioadmin`
  
- **Grafana**: http://localhost:3001
  - Username: `admin`
  - Password: `admin`
  
- **Prometheus**: http://localhost:9090

## First Time Setup

### 1. Pull Ollama Model

The first time you run, you need to download the LLM model:

```bash
# Enter the Ollama container
docker-compose exec ollama bash

# Pull the model (this may take a few minutes)
ollama pull llama2

# Exit the container
exit
```

### 2. Initialize Database

The database will be automatically initialized on first run. Check logs:

```bash
docker-compose logs backend | grep "migration"
```

### 3. Create MinIO Bucket

```bash
# Enter MinIO container
docker-compose exec minio bash

# Create bucket
mc alias set local http://localhost:9000 minioadmin minioadmin
mc mb local/automl-artifacts

# Exit
exit
```

Or use the MinIO Console at http://localhost:9001

## Using the Platform

### Step 1: Open Frontend

Navigate to http://localhost:3000

You should see the **Home** page with a list of runs (empty initially).

### Step 2: Create a New Run

1. Click **"New Run"** button
2. Enter a problem statement, e.g.:
   ```
   Predict customer churn based on usage patterns and demographics
   ```
3. Choose dataset option:
   - ✅ Check "I have my own dataset" to upload a file
   - ⬜ Leave unchecked to auto-search from Kaggle/HuggingFace/UCI
4. Set training budget (default: 20 minutes)
5. Click **"Create Run"**

### Step 3: Watch Agents Work

You'll be redirected to the **Run Details** page where you can:

- 📊 See overall progress bar
- 👀 Watch each of the 8 agents work in real-time
- 📝 View live logs in terminal-style viewer
- 🔍 Click any agent to filter its logs
- ⏱️ See timestamps for each operation

### Step 4: View Results

When the run completes, you'll see:

- 📈 **Model Performance Metrics** (Accuracy, F1, Precision, Recall)
- 💡 **Recommendations** (High/Medium/Low priority)
- 🔍 **Key Insights** about your model
- 🚀 **Deployment Instructions** (Docker commands)

## Monitoring

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f ollama

# Last 100 lines
docker-compose logs --tail=100 backend
```

### Check Service Health

```bash
# Check all services
docker-compose ps

# Check specific service
docker-compose ps backend

# Check backend health endpoint
curl http://localhost:8000/health
```

### Resource Usage

```bash
# See resource usage
docker stats

# See disk usage
docker system df
```

## Troubleshooting

### Services Won't Start

**Problem**: Docker containers fail to start

**Solutions**:
```bash
# Check Docker is running
docker info

# Check available resources
docker system df

# Clean up old containers
docker-compose down -v
docker system prune -a

# Restart Docker Desktop
```

### Backend API Not Responding

**Problem**: Backend returns 500 errors

**Solutions**:
```bash
# Check backend logs
docker-compose logs backend

# Check database connection
docker-compose exec postgres psql -U automl -d automl -c "SELECT 1;"

# Restart backend
docker-compose restart backend
```

### Ollama Model Not Found

**Problem**: "Model not found" errors

**Solution**:
```bash
# Pull the model
docker-compose exec ollama ollama pull llama2

# Verify model exists
docker-compose exec ollama ollama list
```

### Frontend Can't Connect to Backend

**Problem**: Network errors in browser console

**Solutions**:
```bash
# Check backend is running
curl http://localhost:8000/health

# Check CORS settings in backend
docker-compose logs backend | grep CORS

# Restart frontend
docker-compose restart frontend
```

### Database Connection Errors

**Problem**: "Connection refused" to PostgreSQL

**Solutions**:
```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Check PostgreSQL logs
docker-compose logs postgres

# Restart PostgreSQL
docker-compose restart postgres

# Wait for health check
docker-compose exec postgres pg_isready -U automl
```

### Out of Memory

**Problem**: Services crash with OOM errors

**Solutions**:
- Increase Docker Desktop memory limit (Settings → Resources)
- Recommended: 8GB minimum, 16GB ideal
- Close other applications
- Restart Docker Desktop

### Port Already in Use

**Problem**: "Port 8000 is already allocated"

**Solutions**:
```bash
# Find what's using the port (Windows)
netstat -ano | findstr :8000

# Find what's using the port (Linux/Mac)
lsof -i :8000

# Kill the process or change port in docker-compose.yml
```

## Stopping the Platform

### Graceful Shutdown

```bash
# Stop all services (keeps data)
docker-compose down

# Stop and remove volumes (deletes data)
docker-compose down -v
```

### Quick Stop

```bash
# Stop all containers
docker-compose stop

# Start again
docker-compose start
```

## Development Mode

### Hot Reload

Both backend and frontend support hot reload:

- **Backend**: Changes to Python files auto-reload
- **Frontend**: Changes to React files auto-reload

### Running Tests

```bash
# Backend tests
docker-compose exec backend pytest tests/ -v

# Frontend tests
docker-compose exec frontend npm test

# With coverage
docker-compose exec backend pytest tests/ --cov=src
```

### Database Migrations

```bash
# Create new migration
docker-compose exec backend alembic revision --autogenerate -m "description"

# Apply migrations
docker-compose exec backend alembic upgrade head

# Rollback
docker-compose exec backend alembic downgrade -1
```

## Production Deployment

For production deployment, see:
- `CICD_PIPELINE.md` - CI/CD setup
- `SETUP_CICD.md` - Azure deployment guide
- `terraform/` - Infrastructure as code

## Performance Tips

### Speed Up Startup

```bash
# Pull images beforehand
docker-compose pull

# Build images in parallel
docker-compose build --parallel
```

### Optimize Resource Usage

1. Limit Ollama to specific models
2. Reduce PostgreSQL shared_buffers if low on RAM
3. Use Redis for caching frequently accessed data
4. Enable Docker BuildKit for faster builds

### Monitor Performance

- Use Grafana dashboards: http://localhost:3001
- Check Prometheus metrics: http://localhost:9090
- View backend metrics: http://localhost:8000/metrics

## Useful Commands

```bash
# Restart specific service
docker-compose restart backend

# Rebuild and restart
docker-compose up -d --build backend

# View service logs
docker-compose logs -f backend

# Execute command in container
docker-compose exec backend python -c "print('Hello')"

# Access database
docker-compose exec postgres psql -U automl -d automl

# Access Redis
docker-compose exec redis redis-cli

# Clean everything
docker-compose down -v
docker system prune -a --volumes
```

## Next Steps

1. ✅ Start the platform
2. ✅ Create your first ML run
3. ✅ Watch agents work in real-time
4. ✅ Review results and recommendations
5. ✅ Deploy your model
6. ✅ Set up CI/CD pipeline
7. ✅ Deploy to production

## Support

If you encounter issues:

1. Check logs: `docker-compose logs -f`
2. Check service status: `docker-compose ps`
3. Review troubleshooting section above
4. Check documentation in `docs/` folder

## Summary

Your AutoML platform is now ready to run! 🎉

```bash
# Start everything
docker-compose up -d

# Open browser
http://localhost:3000

# Create a run and watch the magic happen! ✨
```
