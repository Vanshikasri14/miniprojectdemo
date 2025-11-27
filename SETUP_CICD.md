# CI/CD Setup Guide

## Quick Start: Setting Up Your CI/CD Pipeline

Follow these steps to get your CI/CD pipeline running.

## Step 1: Fork/Clone Repository

```bash
git clone https://github.com/your-username/automl-platform.git
cd automl-platform
```

## Step 2: Set Up Docker Hub

1. Create account at https://hub.docker.com
2. Create access token:
   - Account Settings → Security → New Access Token
   - Name: `github-actions`
   - Copy the token

3. Add to GitHub Secrets:
   - Go to your repo → Settings → Secrets and variables → Actions
   - Add `DOCKER_USERNAME`: your Docker Hub username
   - Add `DOCKER_PASSWORD`: the access token you copied

## Step 3: Set Up Azure (Optional for Deployment)

### Create Azure Resources

```bash
# Login to Azure
az login

# Create resource groups
az group create --name automl-staging-rg --location eastus
az group create --name automl-prod-rg --location eastus

# Create service principal
az ad sp create-for-rbac \
  --name "automl-github-actions" \
  --role contributor \
  --scopes /subscriptions/{your-subscription-id} \
  --sdk-auth
```

Copy the JSON output and add as `AZURE_CREDENTIALS` secret.

### Create Azure Static Web Apps

```bash
# Staging
az staticwebapp create \
  --name automl-staging \
  --resource-group automl-staging-rg \
  --location eastus

# Production
az staticwebapp create \
  --name automl-prod \
  --resource-group automl-prod-rg \
  --location eastus
```

Get deployment tokens:
```bash
# Staging
az staticwebapp secrets list \
  --name automl-staging \
  --resource-group automl-staging-rg \
  --query "properties.apiKey" -o tsv

# Production
az staticwebapp secrets list \
  --name automl-prod \
  --resource-group automl-prod-rg \
  --query "properties.apiKey" -o tsv
```

Add as secrets:
- `AZURE_STATIC_WEB_APPS_API_TOKEN_STAGING`
- `AZURE_STATIC_WEB_APPS_API_TOKEN_PROD`

### Create Azure Database

```bash
# Staging PostgreSQL
az postgres flexible-server create \
  --name automl-staging-db \
  --resource-group automl-staging-rg \
  --location eastus \
  --admin-user automl \
  --admin-password {strong-password} \
  --sku-name Standard_B1ms \
  --tier Burstable \
  --storage-size 32

# Production PostgreSQL
az postgres flexible-server create \
  --name automl-prod-db \
  --resource-group automl-prod-rg \
  --location eastus \
  --admin-user automl \
  --admin-password {strong-password} \
  --sku-name Standard_D2s_v3 \
  --tier GeneralPurpose \
  --storage-size 128
```

Get connection strings and add as secrets:
- `STAGING_DATABASE_URL`: `postgresql://automl:{password}@automl-staging-db.postgres.database.azure.com:5432/automl`
- `PROD_DATABASE_URL`: `postgresql://automl:{password}@automl-prod-db.postgres.database.azure.com:5432/automl`

### Create Azure Redis

```bash
# Staging
az redis create \
  --name automl-staging-redis \
  --resource-group automl-staging-rg \
  --location eastus \
  --sku Basic \
  --vm-size c0

# Production
az redis create \
  --name automl-prod-redis \
  --resource-group automl-prod-rg \
  --location eastus \
  --sku Standard \
  --vm-size c1
```

Get connection strings and add as secrets:
- `STAGING_REDIS_URL`
- `PROD_REDIS_URL`

### Create Azure Storage

```bash
# Staging
az storage account create \
  --name automlstagingstorage \
  --resource-group automl-staging-rg \
  --location eastus \
  --sku Standard_LRS

# Production
az storage account create \
  --name automlprodstorage \
  --resource-group automl-prod-rg \
  --location eastus \
  --sku Standard_GRS
```

Get connection strings:
```bash
# Staging
az storage account show-connection-string \
  --name automlstagingstorage \
  --resource-group automl-staging-rg

# Production
az storage account show-connection-string \
  --name automlprodstorage \
  --resource-group automl-prod-rg
```

Add as secrets:
- `STAGING_STORAGE_CONNECTION_STRING`
- `PROD_STORAGE_CONNECTION_STRING`

## Step 4: Set Up Ollama (LLM Service)

### Option A: Use Azure Container Instances

```bash
# Staging
az container create \
  --resource-group automl-staging-rg \
  --name ollama-staging \
  --image ollama/ollama \
  --dns-name-label ollama-staging \
  --ports 11434 \
  --cpu 2 \
  --memory 4

# Production
az container create \
  --resource-group automl-prod-rg \
  --name ollama-prod \
  --image ollama/ollama \
  --dns-name-label ollama-prod \
  --ports 11434 \
  --cpu 4 \
  --memory 8
```

Add as secrets:
- `STAGING_OLLAMA_URL`: `http://ollama-staging.azurecontainer.io:11434`
- `PROD_OLLAMA_URL`: `http://ollama-prod.azurecontainer.io:11434`

### Option B: Use External Service

If you have Ollama running elsewhere, just add the URLs as secrets.

## Step 5: Configure GitHub Secrets

Go to your repository → Settings → Secrets and variables → Actions

Add all these secrets:

### Required for CI/CD
- ✅ `DOCKER_USERNAME`
- ✅ `DOCKER_PASSWORD`

### Required for Deployment (if using Azure)
- ✅ `AZURE_CREDENTIALS`
- ✅ `AZURE_STATIC_WEB_APPS_API_TOKEN_STAGING`
- ✅ `AZURE_STATIC_WEB_APPS_API_TOKEN_PROD`
- ✅ `STAGING_DATABASE_URL`
- ✅ `STAGING_REDIS_URL`
- ✅ `STAGING_OLLAMA_URL`
- ✅ `STAGING_STORAGE_CONNECTION_STRING`
- ✅ `PROD_DATABASE_URL`
- ✅ `PROD_REDIS_URL`
- ✅ `PROD_OLLAMA_URL`
- ✅ `PROD_STORAGE_CONNECTION_STRING`

## Step 6: Test the Pipeline

### Push to Trigger Pipeline

```bash
git add .
git commit -m "feat: add dynamic features and CI/CD"
git push origin main
```

### Watch Pipeline Run

1. Go to your repository
2. Click "Actions" tab
3. See your workflow running
4. Click on the workflow to see details

### Expected Flow

```
✓ Lint Backend (2 min)
✓ Test Backend (3 min)
  ✓ Verify all 8 agents
  ✓ Verify workflow orchestrator
  ✓ Run tests with coverage
✓ Lint Frontend (2 min)
  ✓ Verify pages exist
  ✓ ESLint
  ✓ Type check
  ✓ Build
✓ Build Backend (3 min)
✓ Build Frontend (2 min)
✓ Deploy Staging (5 min)
  ✓ Backend to ACI
  ✓ Frontend to SWA
  ✓ Smoke tests
⏸ Deploy Production (waiting for approval)
```

## Step 7: Approve Production Deployment

1. Go to Actions tab
2. Click on the workflow run
3. Click "Review deployments"
4. Select "production"
5. Click "Approve and deploy"

## Minimal Setup (No Azure)

If you just want CI/CD without deployment:

### Required Secrets (Minimal)
- `DOCKER_USERNAME`
- `DOCKER_PASSWORD`

### Modify Workflow

Comment out deployment jobs in `.github/workflows/ci-cd.yml`:

```yaml
# deploy-staging:
#   ... (comment out entire job)

# deploy-production:
#   ... (comment out entire job)
```

This will still:
- ✅ Lint your code
- ✅ Run tests
- ✅ Verify all agents
- ✅ Build Docker images
- ✅ Push to Docker Hub

## Verification Checklist

After setup, verify:

- [ ] Pipeline runs on push to main
- [ ] All lint checks pass
- [ ] All tests pass
- [ ] Agent verification succeeds
- [ ] Docker images build
- [ ] Images pushed to Docker Hub
- [ ] (Optional) Staging deploys successfully
- [ ] (Optional) Production requires approval
- [ ] (Optional) Smoke tests pass

## Troubleshooting

### "Docker login failed"
- Check `DOCKER_USERNAME` and `DOCKER_PASSWORD` secrets
- Regenerate Docker Hub access token

### "Azure login failed"
- Check `AZURE_CREDENTIALS` secret
- Regenerate service principal

### "Agent verification failed"
- Ensure all agent files exist in `backend/src/agents/`
- Check for import errors

### "Frontend build failed"
- Run `npm run build` locally
- Fix TypeScript errors
- Check for missing dependencies

## Next Steps

1. ✅ Set up monitoring (Azure Application Insights)
2. ✅ Configure alerts for failed deployments
3. ✅ Set up branch protection rules
4. ✅ Require CI to pass before merging
5. ✅ Add deployment notifications (Slack, Discord, etc.)

## Summary

Your CI/CD pipeline is now:
- ✅ Automatically testing all code
- ✅ Verifying all 8 agents exist
- ✅ Building Docker images
- ✅ Deploying to staging/production
- ✅ Running smoke tests
- ✅ Ready for production use!

Happy deploying! 🚀
