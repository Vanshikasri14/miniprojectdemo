# CI/CD Pipeline Documentation

## Overview
Your AutoML platform has a comprehensive CI/CD pipeline that automatically tests, builds, and deploys your application to Azure.

## Pipeline Stages

### 1. **Lint Backend** 🔍
**Triggers**: Push to main/develop, Pull requests to main

**Steps**:
- Sets up Python 3.10
- Installs linting tools (Black, Ruff, MyPy)
- Runs Black for code formatting checks
- Runs Ruff for linting
- Runs MyPy for type checking

**What it validates**:
- Code follows Python style guidelines
- No syntax errors
- Type hints are correct
- All imports are valid

### 2. **Test Backend** 🧪
**Triggers**: Push to main/develop, Pull requests to main

**Services**:
- PostgreSQL 15 (database)
- Redis 7 (caching)

**Steps**:
- Sets up Python 3.10
- Installs all dependencies
- **Verifies all 8 agents exist** ✨ (NEW!)
  - ProblemStatementAgent
  - DataCollectionAgent
  - PreprocessingAgent
  - FeatureEngineeringAgent
  - TrainingAgent
  - EvaluationAgent
  - DeploymentAgent
  - ReportGenerationAgent
- **Verifies workflow orchestrator** ✨ (NEW!)
- Runs pytest with coverage
- Uploads coverage to Codecov

**Environment Variables**:
- `DATABASE_URL`: PostgreSQL connection
- `REDIS_URL`: Redis connection
- `OLLAMA_BASE_URL`: LLM service
- `AZURE_STORAGE_CONNECTION_STRING`: Storage

### 3. **Lint Frontend** 🎨
**Triggers**: Push to main/develop, Pull requests to main

**Steps**:
- Sets up Node.js 20
- Installs dependencies
- **Verifies new pages exist** ✨ (NEW!)
  - RunDetails.tsx
  - NewRun.tsx
  - Home.tsx
- Runs ESLint
- Runs TypeScript type checking
- **Builds frontend** ✨ (NEW!)

### 4. **Build Backend** 🐳
**Triggers**: After lint and test pass

**Steps**:
- Sets up Docker Buildx
- Logs into Docker Hub
- Builds backend Docker image
- Pushes with tags:
  - `automl-backend:latest`
  - `automl-backend:<commit-sha>`
- Uses layer caching for faster builds

### 5. **Build Frontend** 🐳
**Triggers**: After lint passes

**Steps**:
- Sets up Docker Buildx
- Logs into Docker Hub
- Builds frontend Docker image
- Pushes with tags:
  - `automl-frontend:latest`
  - `automl-frontend:<commit-sha>`
- Uses layer caching

### 6. **Deploy Staging** 🚀
**Triggers**: Only on main branch, after builds complete

**Environment**: staging

**Steps**:
- Installs Azure CLI
- Logs into Azure
- **Deploys backend to Azure Container Instances**
  - Resource group: `automl-staging-rg`
  - Container: `automl-backend-staging`
  - DNS: `automl-backend-staging.azurecontainer.io`
  - Port: 8000
- **Deploys frontend to Azure Static Web Apps**
- **Runs smoke tests**
  - Checks health endpoint
  - Validates deployment

### 7. **Deploy Production** 🎯
**Triggers**: Only on main branch, after staging succeeds

**Environment**: production (requires manual approval)

**Steps**:
- Installs Azure CLI
- Logs into Azure
- **Deploys backend to Azure Container Instances**
  - Resource group: `automl-prod-rg`
  - Container: `automl-backend-prod`
  - DNS: `automl-backend-prod.azurecontainer.io`
  - Port: 8000
- **Deploys frontend to Azure Static Web Apps**
- **Runs smoke tests**
- **Sends deployment notification**

## Pipeline Flow

```
┌─────────────────────────────────────────────────────────────┐
│                     Push to main/develop                     │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │                                         │
        ▼                                         ▼
┌──────────────┐                        ┌──────────────┐
│ Lint Backend │                        │Lint Frontend │
│   - Black    │                        │  - ESLint    │
│   - Ruff     │                        │  - TypeCheck │
│   - MyPy     │                        │  - Build     │
└──────────────┘                        └──────────────┘
        │                                         │
        ▼                                         │
┌──────────────┐                                 │
│Test Backend  │                                 │
│  - Verify    │                                 │
│    Agents    │                                 │
│  - Pytest    │                                 │
│  - Coverage  │                                 │
└──────────────┘                                 │
        │                                         │
        ▼                                         ▼
┌──────────────┐                        ┌──────────────┐
│Build Backend │                        │Build Frontend│
│   Docker     │                        │   Docker     │
└──────────────┘                        └──────────────┘
        │                                         │
        └─────────────────┬───────────────────────┘
                          ▼
                ┌──────────────────┐
                │ Deploy Staging   │
                │  - Backend ACI   │
                │  - Frontend SWA  │
                │  - Smoke Tests   │
                └──────────────────┘
                          │
                          ▼
                ┌──────────────────┐
                │Deploy Production │
                │ (Manual Approval)│
                │  - Backend ACI   │
                │  - Frontend SWA  │
                │  - Smoke Tests   │
                │  - Notification  │
                └──────────────────┘
```

## Required Secrets

### Docker Hub
- `DOCKER_USERNAME`: Your Docker Hub username
- `DOCKER_PASSWORD`: Your Docker Hub password/token

### Azure
- `AZURE_CREDENTIALS`: Azure service principal credentials
- `AZURE_STATIC_WEB_APPS_API_TOKEN_STAGING`: Staging SWA token
- `AZURE_STATIC_WEB_APPS_API_TOKEN_PROD`: Production SWA token

### Staging Environment
- `STAGING_DATABASE_URL`: PostgreSQL connection string
- `STAGING_REDIS_URL`: Redis connection string
- `STAGING_OLLAMA_URL`: Ollama LLM service URL
- `STAGING_STORAGE_CONNECTION_STRING`: Azure Storage connection

### Production Environment
- `PROD_DATABASE_URL`: PostgreSQL connection string
- `PROD_REDIS_URL`: Redis connection string
- `PROD_OLLAMA_URL`: Ollama LLM service URL
- `PROD_STORAGE_CONNECTION_STRING`: Azure Storage connection

## Setting Up Secrets

### In GitHub:
1. Go to your repository
2. Settings → Secrets and variables → Actions
3. Click "New repository secret"
4. Add each secret listed above

### Azure Service Principal:
```bash
az ad sp create-for-rbac \
  --name "automl-github-actions" \
  --role contributor \
  --scopes /subscriptions/{subscription-id}/resourceGroups/{resource-group} \
  --sdk-auth
```

Copy the JSON output to `AZURE_CREDENTIALS` secret.

## New Features in CI/CD ✨

### 1. **Agent Verification**
The pipeline now verifies all 8 agents exist and can be imported:
- Problem Statement Agent
- Data Collection Agent
- Preprocessing Agent
- Feature Engineering Agent
- Training Agent
- Evaluation Agent
- Deployment Agent
- **Report Generation Agent** (NEW!)

### 2. **Workflow Orchestrator Check**
Validates that the orchestrator can initialize with all agents.

### 3. **Frontend Component Verification**
Checks that all new pages exist:
- RunDetails.tsx (real-time monitoring)
- NewRun.tsx (with dataset upload)
- Home.tsx

### 4. **Frontend Build Step**
Ensures the frontend builds successfully before deployment.

### 5. **Enhanced Deployment**
- Deploys to Azure Container Instances
- Deploys to Azure Static Web Apps
- Runs smoke tests
- Sends notifications

## Running Locally

### Backend Tests
```bash
cd backend
pytest tests/ -v --cov=src
```

### Frontend Tests
```bash
cd frontend
npm run lint
npm run type-check
npm run build
```

### Docker Build
```bash
# Backend
docker build -t automl-backend ./backend

# Frontend
docker build -t automl-frontend ./frontend
```

## Monitoring Pipeline

### View Pipeline Status
- Go to your repository
- Click "Actions" tab
- See all workflow runs

### Pipeline Badges
Add to your README.md:
```markdown
![CI/CD](https://github.com/your-username/automl-platform/workflows/CI%2FCD%20Pipeline/badge.svg)
```

## Troubleshooting

### Pipeline Fails on Agent Verification
**Issue**: New agent not found
**Solution**: Ensure the agent file exists in `backend/src/agents/`

### Frontend Build Fails
**Issue**: TypeScript errors
**Solution**: Run `npm run type-check` locally and fix errors

### Deployment Fails
**Issue**: Azure credentials invalid
**Solution**: Regenerate service principal and update secret

### Smoke Tests Fail
**Issue**: Service not responding
**Solution**: Check Azure Container Instances logs

## Best Practices

1. **Always run tests locally** before pushing
2. **Use feature branches** for development
3. **Create pull requests** to main
4. **Wait for CI to pass** before merging
5. **Monitor staging** before promoting to production
6. **Use semantic versioning** for releases

## Deployment URLs

### Staging
- Backend: `https://automl-backend-staging.azurecontainer.io`
- Frontend: `https://automl-staging.azurestaticapps.net`

### Production
- Backend: `https://automl-backend-prod.azurecontainer.io`
- Frontend: `https://automl-platform.azurestaticapps.net`

## Summary

✅ Your CI/CD pipeline is **production-ready** and includes:
- Comprehensive testing (backend + frontend)
- Agent verification (all 8 agents)
- Docker image building
- Automated Azure deployment
- Smoke testing
- Staging → Production flow

The pipeline automatically validates all new features including:
- Report Generation Agent
- RunDetails page
- Dataset upload functionality
- Real-time monitoring

Every push to main triggers the full pipeline, ensuring your platform is always tested and deployable!
