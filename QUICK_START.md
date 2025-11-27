# ⚡ Quick Start Guide

## Get Your AutoML Platform Running in 5 Minutes!

---

## Prerequisites

✅ **Docker Desktop** installed and running
✅ **8GB RAM** available
✅ **20GB disk space**

Don't have Docker? See `RUN_WITHOUT_DOCKER.md`

---

## Step 1: Start the Platform (30 seconds)

### Windows
```cmd
start-platform.bat
```

### Linux/Mac
```bash
chmod +x start-platform.sh
./start-platform.sh
```

### Or manually:
```bash
docker-compose up -d
```

---

## Step 2: Wait for Services (1-2 minutes)

Watch the startup:
```bash
docker-compose logs -f
```

Press `Ctrl+C` when you see:
```
backend_1  | INFO:     Application startup complete.
frontend_1 | VITE ready in 1234 ms
```

---

## Step 3: Pull LLM Model (2 minutes, first time only)

```bash
# Enter Ollama container
docker-compose exec ollama bash

# Pull model
ollama pull llama2

# Exit
exit
```

---

## Step 4: Open the Platform

Open your browser:
```
http://localhost:3000
```

You should see the **AutoML Platform** home page!

---

## Step 5: Create Your First ML Run (1 minute)

1. Click **"New Run"** button

2. Enter a problem statement:
   ```
   Predict customer churn based on usage patterns
   ```

3. Leave "I have my own dataset" **unchecked**
   (Let the system find a dataset automatically)

4. Click **"Create Run"**

---

## Step 6: Watch the Magic! ✨

You'll be redirected to the **Run Details** page where you can:

- 📊 See the progress bar fill up (0% → 100%)
- 👀 Watch each of the 8 agents work in real-time
- 📝 View live logs streaming
- ⏱️ See timestamps for each operation

**The 8 agents will execute sequentially:**

1. 🎯 **Problem Understanding** (2s) - Analyzing your problem
2. 📊 **Data Collection** (15s) - Finding best dataset
3. 🧹 **Preprocessing** (10s) - Cleaning data
4. ⚙️ **Feature Engineering** (8s) - Creating features
5. 🤖 **Training** (45s) - Training models
6. 📈 **Evaluation** (10s) - Evaluating performance
7. 🚀 **Deployment** (5s) - Preparing deployment
8. 📝 **Report Generation** (15s) - Creating report

**Total time: ~2 minutes**

---

## Step 7: View Results

When complete, you'll see:

### 📊 Model Performance
```
┌──────────┬────────┐
│ Accuracy │ 93.8%  │
│ F1 Score │ 92.1%  │
│ Precision│ 94.2%  │
│ Recall   │ 90.3%  │
└──────────┴────────┘
```

### 💡 Recommendations
- High priority improvements
- Medium priority suggestions
- Low priority enhancements

### 🔍 Key Insights
- Model strengths and weaknesses
- Feature importance
- Production readiness

### 🚀 Deployment
- Docker commands ready to copy
- API code generated
- Dockerfile created

---

## What Just Happened?

In just 2 minutes, your AutoML platform:

✅ Understood your ML problem
✅ Found and downloaded a dataset from Kaggle
✅ Cleaned and prepared the data
✅ Engineered optimal features
✅ Trained 4 different models
✅ Selected the best model (XGBoost)
✅ Evaluated performance comprehensively
✅ Generated deployment artifacts
✅ Created a full report with recommendations

**All automatically, with full transparency!**

---

## Next Steps

### Try Different Problems

```
"Predict house prices based on features"
"Classify images of cats and dogs"
"Forecast sales for next quarter"
"Detect fraudulent transactions"
```

### Upload Your Own Dataset

1. Click "New Run"
2. Check "I have my own dataset"
3. Upload CSV, Excel, Parquet, or JSON
4. Watch agents work with your data!

### Explore the Platform

- **API Docs**: http://localhost:8000/docs
- **MinIO Console**: http://localhost:9001 (minioadmin/minioadmin)
- **Grafana**: http://localhost:3001 (admin/admin)
- **Prometheus**: http://localhost:9090

---

## Troubleshooting

### Services Won't Start

```bash
# Check Docker is running
docker info

# Restart Docker Desktop
# Then try again
docker-compose up -d
```

### Backend Not Responding

```bash
# Check logs
docker-compose logs backend

# Restart backend
docker-compose restart backend
```

### Ollama Model Not Found

```bash
# Pull the model
docker-compose exec ollama ollama pull llama2

# Verify
docker-compose exec ollama ollama list
```

### Port Already in Use

```bash
# Stop all containers
docker-compose down

# Check what's using the port
# Windows:
netstat -ano | findstr :8000

# Linux/Mac:
lsof -i :8000

# Kill the process or change port in docker-compose.yml
```

---

## Stopping the Platform

```bash
# Stop all services (keeps data)
docker-compose down

# Stop and remove all data
docker-compose down -v
```

---

## Useful Commands

```bash
# View all logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Check service status
docker-compose ps

# Restart a service
docker-compose restart backend

# Rebuild and restart
docker-compose up -d --build backend

# Access database
docker-compose exec postgres psql -U automl -d automl

# Access Redis
docker-compose exec redis redis-cli

# Clean everything
docker-compose down -v
docker system prune -a
```

---

## Service URLs

| Service | URL | Credentials |
|---------|-----|-------------|
| Frontend | http://localhost:3000 | - |
| Backend API | http://localhost:8000 | - |
| API Docs | http://localhost:8000/docs | - |
| MinIO Console | http://localhost:9001 | minioadmin / minioadmin |
| Grafana | http://localhost:3001 | admin / admin |
| Prometheus | http://localhost:9090 | - |

---

## What's Running?

```bash
docker-compose ps
```

You should see:
- ✅ backend (Port 8000)
- ✅ frontend (Port 3000)
- ✅ postgres (Port 5432)
- ✅ redis (Port 6379)
- ✅ minio (Ports 9000, 9001)
- ✅ ollama (Port 11434)
- ✅ prometheus (Port 9090)
- ✅ grafana (Port 3001)

---

## Performance Tips

### Speed Up Startup

```bash
# Pull images beforehand
docker-compose pull

# Build in parallel
docker-compose build --parallel
```

### Reduce Resource Usage

Edit `docker-compose.yml` and add:
```yaml
services:
  backend:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
```

---

## Example Problems to Try

### Classification
```
Predict customer churn based on usage patterns
Classify email as spam or not spam
Predict loan default risk
Diagnose disease from symptoms
```

### Regression
```
Predict house prices based on features
Forecast sales for next quarter
Estimate delivery time
Predict energy consumption
```

### Time Series
```
Forecast stock prices
Predict website traffic
Estimate seasonal demand
```

---

## Getting Help

1. **Check logs**: `docker-compose logs -f`
2. **Check status**: `docker-compose ps`
3. **Read docs**: See `RUN_GUIDE.md`
4. **Restart**: `docker-compose restart`
5. **Clean start**: `docker-compose down -v && docker-compose up -d`

---

## Summary

You now have a **fully functional AutoML platform** running locally!

**What you can do**:
- ✅ Create unlimited ML runs
- ✅ Upload your own datasets
- ✅ Watch agents work in real-time
- ✅ Get comprehensive reports
- ✅ Deploy models instantly

**Time to first model**: ~2 minutes
**Lines of code written**: 0
**ML expertise required**: None

---

## 🎉 Congratulations!

You're now running a production-grade AutoML platform!

**Go create some amazing ML models!** 🚀

---

## Next: Learn More

- `DEMO_SIMULATION.md` - See a complete walkthrough
- `COMPLETE_SYSTEM_OVERVIEW.md` - Understand the architecture
- `CICD_PIPELINE.md` - Set up CI/CD
- `SETUP_CICD.md` - Deploy to Azure

---

**Happy ML-ing!** ✨🤖📊
