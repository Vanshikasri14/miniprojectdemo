# 🤖 AutoML Platform

<div align="center">

**An intelligent, production-ready, agentic AutoML platform powered by LangChain, LangGraph, and Ollama**

[![CI/CD](https://img.shields.io/badge/CI%2FCD-passing-brightgreen)](https://github.com/your-username/automl-platform/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![React 18](https://img.shields.io/badge/react-18-blue.svg)](https://reactjs.org/)

[Features](#-features) • [Quick Start](#-quick-start) • [Documentation](#-documentation) • [Architecture](#-architecture)

</div>

---

## ✨ Features

### 🤖 8 Specialized AI Agents
- **Problem Statement Agent** 🎯 - Understands and parses ML problems
- **Data Collection Agent** 📊 - Searches Kaggle, HuggingFace, and UCI
- **Preprocessing Agent** 🧹 - Cleans and prepares data
- **Feature Engineering Agent** ⚙️ - Creates optimal features
- **Training Agent** 🤖 - Trains and optimizes models
- **Evaluation Agent** 📈 - Evaluates performance comprehensively
- **Deployment Agent** 🚀 - Prepares deployment artifacts
- **Report Generation Agent** 📝 - Creates comprehensive reports

### 🎨 Real-Time Monitoring
- Live agent progress tracking
- Real-time log streaming (updates every 2 seconds)
- Interactive dashboards
- Performance metrics visualization

### 🔄 Intelligent Automation
- LLM-powered decision making
- Automatic dataset discovery from 3 sources
- Smart feature engineering
- Multi-model training (RF, XGBoost, LightGBM, etc.)
- Hyperparameter optimization

### 🚀 Production-Ready
- Full CI/CD pipeline with GitHub Actions
- Docker containerization
- Azure deployment ready
- Comprehensive monitoring and logging
- Extensive testing

---

## 🚀 Quick Start

### Prerequisites

- **Docker Desktop** (recommended)
- OR Python 3.10+ and Node.js 20+ (for manual setup)

### Option 1: Docker (Recommended - 5 minutes)

```bash
# Clone the repository
git clone https://github.com/your-username/automl-platform.git
cd automl-platform

# Complete setup (installs dependencies, starts services, pulls LLM model)
make setup

# Or start manually:
docker-compose up -d
```

**Access the platform:**
- 🌐 **Frontend**: http://localhost:3000
- 🔧 **Backend API**: http://localhost:8000
- 📚 **API Docs**: http://localhost:8000/docs
- 📊 **Grafana**: http://localhost:3001 (admin/admin)
- 🗄️ **MinIO**: http://localhost:9001 (minioadmin/minioadmin)

### Option 2: Manual Setup

See [RUN_WITHOUT_DOCKER.md](RUN_WITHOUT_DOCKER.md) for detailed instructions.

---

## 📖 Documentation

| Document | Description |
|----------|-------------|
| [QUICK_START.md](QUICK_START.md) | Get running in 5 minutes |
| [RUN_GUIDE.md](RUN_GUIDE.md) | Complete Docker guide |
| [RUN_WITHOUT_DOCKER.md](RUN_WITHOUT_DOCKER.md) | Manual setup guide |
| [DEMO_SIMULATION.md](DEMO_SIMULATION.md) | Complete demo walkthrough |
| [COMPLETE_SYSTEM_OVERVIEW.md](COMPLETE_SYSTEM_OVERVIEW.md) | Full system documentation |
| [SYSTEM_ARCHITECTURE_DIAGRAM.md](SYSTEM_ARCHITECTURE_DIAGRAM.md) | Visual architecture |
| [CICD_PIPELINE.md](CICD_PIPELINE.md) | CI/CD documentation |
| [SETUP_CICD.md](SETUP_CICD.md) | CI/CD setup guide |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (React)                      │
│  - Real-time monitoring  - Dataset upload               │
│  - Agent visualization   - Results display               │
└─────────────────────────────────────────────────────────┘
                           ↕ REST API
┌─────────────────────────────────────────────────────────┐
│                  Backend (FastAPI)                       │
│  - LangGraph Orchestrator  - 8 AI Agents                │
│  - State Management        - LLM Integration             │
└─────────────────────────────────────────────────────────┘
                           ↕
┌─────────────────────────────────────────────────────────┐
│              Data & Services Layer                       │
│  PostgreSQL  Redis  MinIO  Ollama  Kaggle  HF  UCI     │
└─────────────────────────────────────────────────────────┘
```

### Technology Stack

**Backend:**
- Python 3.10+, FastAPI, LangChain & LangGraph
- SQLAlchemy, Alembic, Pydantic
- Pandas, Scikit-learn, XGBoost, LightGBM, AutoGluon
- Ollama for LLM inference

**Frontend:**
- React 18, TypeScript, Vite
- TailwindCSS, TanStack Query
- Recharts, Framer Motion

**Infrastructure:**
- Docker & Docker Compose
- PostgreSQL 15, Redis 7
- MinIO, Ollama
- Prometheus & Grafana

**Cloud:**
- Azure Container Instances
- Azure Static Web Apps
- Azure Database for PostgreSQL
- Terraform IaC

---

## 🎯 Usage

### Create Your First ML Run

1. **Open the platform**: http://localhost:3000

2. **Click "New Run"**

3. **Enter a problem statement:**
   ```
   Predict customer churn based on usage patterns and demographics
   ```

4. **Choose dataset option:**
   - ✅ Upload your own dataset (CSV, Excel, Parquet, JSON)
   - ⬜ Let the system find one automatically from Kaggle/HuggingFace/UCI

5. **Click "Create Run"**

6. **Watch the magic happen!** 🎉
   - See 8 agents work sequentially
   - View real-time logs
   - Track progress (0-100%)
   - Get comprehensive results in ~2 minutes

### Example Problems to Try

```
Classification:
- "Predict customer churn based on usage patterns"
- "Classify email as spam or not spam"
- "Diagnose disease from symptoms"

Regression:
- "Predict house prices based on features"
- "Forecast sales for next quarter"
- "Estimate delivery time"
```

---

## 🛠️ Development

### Available Commands (Makefile)

```bash
make help              # Show all available commands
make setup             # Complete setup (install + start + migrate + ollama)
make start             # Start all services
make stop              # Stop all services
make restart           # Restart all services
make logs              # View logs from all services
make ps                # Show running services

# Development
make dev-backend       # Run backend in development mode
make dev-frontend      # Run frontend in development mode

# Database
make db-migrate        # Run database migrations
make db-rollback       # Rollback last migration
make db-reset          # Reset database (WARNING: deletes all data)

# Testing
make test              # Run all tests
make test-backend      # Run backend tests
make test-frontend     # Run frontend tests
make test-coverage     # Run tests with coverage

# Code Quality
make lint              # Run linters
make format            # Format code
make type-check        # Run type checking

# Build
make build             # Build Docker images
make build-backend     # Build backend Docker image
make build-frontend    # Build frontend Docker image

# Ollama
make ollama-pull       # Pull Ollama model
make ollama-list       # List Ollama models

# MinIO
make minio-setup       # Setup MinIO bucket

# Cleanup
make clean             # Clean up generated files
make clean-all         # Clean everything including Docker volumes

# Deployment
make deploy-staging    # Deploy to staging
make deploy-prod       # Deploy to production

# Monitoring
make metrics           # Open Prometheus metrics
make grafana           # Open Grafana dashboards
make minio-console     # Open MinIO console

# Health Check
make health            # Check health of all services
```

### Running Tests

```bash
# All tests
make test

# Backend only
make test-backend

# Frontend only
make test-frontend

# With coverage
make test-coverage
```

### Code Quality

```bash
# Lint code
make lint

# Format code
make format

# Type checking
make type-check
```

---

## 📊 Monitoring

### Prometheus Metrics
- API latency and throughput
- Agent execution time
- Error rates
- Resource usage (CPU, memory)

### Grafana Dashboards
- System metrics
- Agent performance
- Custom dashboards

**Access:**
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3001 (admin/admin)

---

## 🚀 Deployment

### Staging

```bash
make deploy-staging
```

### Production

```bash
make deploy-prod
```

See [SETUP_CICD.md](SETUP_CICD.md) for complete deployment guide including:
- Azure resource setup
- GitHub secrets configuration
- CI/CD pipeline setup
- Production deployment

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines

- Follow PEP 8 for Python code
- Use TypeScript for frontend code
- Write tests for new features
- Update documentation
- Run linters before committing

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **LangChain & LangGraph** for agent orchestration
- **Ollama** for local LLM inference
- **Kaggle, HuggingFace, and UCI** for datasets
- **FastAPI** for the amazing web framework
- **React** team for the frontend library
- **AutoGluon** for AutoML capabilities

---

## 📧 Support

- **Issues**: [GitHub Issues](https://github.com/your-username/automl-platform/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-username/automl-platform/discussions)
- **Documentation**: See the `docs/` folder

---

## 🎯 What Makes This Special

### 1. Truly Agentic
- Each agent is autonomous with LLM-powered reasoning
- Sequential workflow with state management
- Intelligent decision-making at each step

### 2. Complete Transparency
- Real-time monitoring of all operations
- Full audit trail with logs
- No black box - see everything as it happens

### 3. Production-Grade
- Full CI/CD pipeline
- Automated testing and deployment
- Comprehensive monitoring
- Error handling and recovery

### 4. User-Friendly
- Beautiful, modern UI
- Real-time updates
- Clear progress indicators
- Actionable recommendations

### 5. Extensible
- Easy to add new agents
- Pluggable data sources
- Configurable workflows
- Modular architecture

---

<div align="center">

**Made with ❤️ for the ML Community**

⭐ Star us on GitHub if you find this project useful!

[Report Bug](https://github.com/your-username/automl-platform/issues) • [Request Feature](https://github.com/your-username/automl-platform/issues)

</div>
