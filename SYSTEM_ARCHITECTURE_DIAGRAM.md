# 🏗️ System Architecture Diagram

## Complete System Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              USER INTERFACE                                  │
│                         (React + TypeScript)                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────────────────┐ │
│  │  Home Page   │  │ New Run Page │  │   Run Details Page (Real-Time)   │ │
│  │              │  │              │  │                                   │ │
│  │ - List runs  │  │ - Problem    │  │ - Progress bar                   │ │
│  │ - Status     │  │ - Dataset    │  │ - Agent pipeline                 │ │
│  │ - Metrics    │  │   upload     │  │ - Live logs                      │ │
│  │              │  │ - Settings   │  │ - Results                        │ │
│  └──────────────┘  └──────────────┘  └──────────────────────────────────┘ │
│                                                                              │
│                              ↕ HTTP/REST API                                │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                            BACKEND API LAYER                                 │
│                          (FastAPI + Python)                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────────────┐ │
│  │  Run Management  │  │ Dataset Operations│  │  Problem Statement       │ │
│  │                  │  │                   │  │                          │ │
│  │ - Create run     │  │ - Search datasets │  │ - Parse                  │ │
│  │ - Get status     │  │ - Upload dataset  │  │ - Generate               │ │
│  │ - Get logs       │  │ - Download        │  │ - Validate               │ │
│  │ - Get results    │  │ - Synthetic data  │  │                          │ │
│  └──────────────────┘  └──────────────────┘  └──────────────────────────┘ │
│                                                                              │
│                              ↕ Internal Calls                               │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                         WORKFLOW ORCHESTRATOR                                │
│                          (LangGraph + State)                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌────────────────────────────────────────────────────────────────────────┐ │
│  │                    Sequential Agent Pipeline                            │ │
│  │                                                                          │ │
│  │  1. Problem Statement → 2. Data Collection → 3. Preprocessing →        │ │
│  │  4. Feature Engineering → 5. Training → 6. Evaluation →                │ │
│  │  7. Deployment → 8. Report Generation                                  │ │
│  │                                                                          │ │
│  │  Each agent:                                                            │ │
│  │  - Receives state                                                       │ │
│  │  - Performs work                                                        │ │
│  │  - Updates state                                                        │ │
│  │  - Logs progress                                                        │ │
│  │  - Passes to next agent                                                 │ │
│  └────────────────────────────────────────────────────────────────────────┘ │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                              8 AI AGENTS                                     │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ 🎯 Problem   │  │ 📊 Data      │  │ 🧹 Preproc   │  │ ⚙️ Feature   │  │
│  │  Statement   │  │  Collection  │  │  -essing     │  │  Engineering │  │
│  │              │  │              │  │              │  │              │  │
│  │ - Parse      │  │ - Check user │  │ - Clean      │  │ - Create     │  │
│  │ - Extract    │  │ - Search 3   │  │ - Encode     │  │ - Select     │  │
│  │ - Identify   │  │   sources    │  │ - Split      │  │ - Scale      │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘  │
│                                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ 🤖 Training  │  │ 📈 Evaluation│  │ 🚀 Deployment│  │ 📝 Report    │  │
│  │              │  │              │  │              │  │  Generation  │  │
│  │ - Train      │  │ - Metrics    │  │ - Generate   │  │ - Summary    │  │
│  │ - Optimize   │  │ - Plots      │  │ - Docker     │  │ - Recommend  │  │
│  │ - Select     │  │ - Card       │  │ - Deploy     │  │ - Insights   │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘  │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                           EXTERNAL SERVICES                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │   Ollama     │  │   Kaggle     │  │ HuggingFace  │  │     UCI      │  │
│  │    (LLM)     │  │    (Data)    │  │    (Data)    │  │   (Data)     │  │
│  │              │  │              │  │              │  │              │  │
│  │ - llama2     │  │ - Datasets   │  │ - Datasets   │  │ - Datasets   │  │
│  │ - Reasoning  │  │ - Search     │  │ - Search     │  │ - Search     │  │
│  │ - Generation │  │ - Download   │  │ - Download   │  │ - Download   │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘  │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                          DATA & STORAGE LAYER                                │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ PostgreSQL   │  │    Redis     │  │    MinIO     │  │   Azure      │  │
│  │  (Database)  │  │   (Cache)    │  │  (Storage)   │  │   Blob       │  │
│  │              │  │              │  │              │  │              │  │
│  │ - Runs       │  │ - Sessions   │  │ - Datasets   │  │ - Datasets   │  │
│  │ - Logs       │  │ - Tasks      │  │ - Models     │  │ - Models     │  │
│  │ - Users      │  │ - Results    │  │ - Artifacts  │  │ - Artifacts  │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘  │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                        MONITORING & OBSERVABILITY                            │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌──────────────────────────┐  ┌──────────────────────────────────────┐   │
│  │      Prometheus          │  │           Grafana                     │   │
│  │      (Metrics)           │  │        (Dashboards)                   │   │
│  │                          │  │                                        │   │
│  │ - API latency            │  │ - System metrics                      │   │
│  │ - Agent execution time   │  │ - Agent performance                   │   │
│  │ - Error rates            │  │ - Resource usage                      │   │
│  │ - Resource usage         │  │ - Custom dashboards                   │   │
│  └──────────────────────────┘  └──────────────────────────────────────┘   │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                            CI/CD PIPELINE                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  GitHub Push → Lint → Test → Build → Deploy Staging → Deploy Production    │
│                                                                              │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────────────┐  │
│  │   Lint     │  │   Test     │  │   Build    │  │   Deploy           │  │
│  │            │  │            │  │            │  │                    │  │
│  │ - Black    │  │ - Pytest   │  │ - Docker   │  │ - Azure ACI        │  │
│  │ - Ruff     │  │ - Coverage │  │ - Push     │  │ - Static Web Apps  │  │
│  │ - MyPy     │  │ - Agents   │  │ - Tag      │  │ - Smoke tests      │  │
│  │ - ESLint   │  │ - E2E      │  │            │  │                    │  │
│  └────────────┘  └────────────┘  └────────────┘  └────────────────────┘  │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Data Flow Diagram

```
┌─────────────┐
│    User     │
└──────┬──────┘
       │ 1. Enters problem statement
       │ 2. Uploads dataset (optional)
       ↓
┌─────────────────────────────────────────────────────────────┐
│                      Frontend (React)                        │
│  - Validates input                                          │
│  - Uploads file (if provided)                               │
│  - Sends API request                                        │
└──────┬──────────────────────────────────────────────────────┘
       │ POST /api/v1/runs
       ↓
┌─────────────────────────────────────────────────────────────┐
│                    Backend API (FastAPI)                     │
│  - Creates initial state                                    │
│  - Starts workflow orchestrator                             │
└──────┬──────────────────────────────────────────────────────┘
       │ Execute workflow
       ↓
┌─────────────────────────────────────────────────────────────┐
│              Workflow Orchestrator (LangGraph)               │
│  - Manages state                                            │
│  - Calls agents sequentially                                │
│  - Handles errors                                           │
└──────┬──────────────────────────────────────────────────────┘
       │ Execute agents
       ↓
┌─────────────────────────────────────────────────────────────┐
│                      Agent Pipeline                          │
│                                                              │
│  Agent 1: Problem Statement                                 │
│    ↓ (state + problem understanding)                        │
│  Agent 2: Data Collection                                   │
│    ↓ (state + dataset)                                      │
│  Agent 3: Preprocessing                                     │
│    ↓ (state + clean data)                                   │
│  Agent 4: Feature Engineering                               │
│    ↓ (state + features)                                     │
│  Agent 5: Training                                          │
│    ↓ (state + model)                                        │
│  Agent 6: Evaluation                                        │
│    ↓ (state + metrics)                                      │
│  Agent 7: Deployment                                        │
│    ↓ (state + deployment artifacts)                         │
│  Agent 8: Report Generation                                 │
│    ↓ (state + report)                                       │
│                                                              │
│  Each agent:                                                │
│  - Logs to database                                         │
│  - Updates state                                            │
│  - Saves artifacts to storage                               │
└──────┬──────────────────────────────────────────────────────┘
       │ Return final state
       ↓
┌─────────────────────────────────────────────────────────────┐
│                    Backend API (FastAPI)                     │
│  - Saves final state to database                            │
│  - Returns response                                         │
└──────┬──────────────────────────────────────────────────────┘
       │ Response
       ↓
┌─────────────────────────────────────────────────────────────┐
│                      Frontend (React)                        │
│  - Polls for status every 2 seconds                         │
│  - Updates UI in real-time                                  │
│  - Shows logs, progress, results                            │
└──────┬──────────────────────────────────────────────────────┘
       │ Display results
       ↓
┌─────────────┐
│    User     │
│  - Views    │
│  - Reviews  │
│  - Deploys  │
└─────────────┘
```

---

## Agent Communication Pattern

```
┌──────────────────────────────────────────────────────────────┐
│                    Workflow State                             │
│  {                                                           │
│    run_id: "uuid",                                           │
│    status: "in_progress",                                    │
│    current_agent: "DataCollectionAgent",                     │
│    problem_statement: "...",                                 │
│    dataset_uri: "...",                                       │
│    model_uri: "...",                                         │
│    evaluation: {...},                                        │
│    metadata: {...}                                           │
│  }                                                           │
└──────────────────────────────────────────────────────────────┘
                           ↕
                    Passed between agents
                           ↕
┌──────────────────────────────────────────────────────────────┐
│                      Agent Pattern                            │
│                                                              │
│  async def execute(state: WorkflowState) -> WorkflowState:  │
│    # 1. Read from state                                     │
│    input_data = state.get("dataset_uri")                    │
│                                                              │
│    # 2. Perform work                                        │
│    result = await self.process(input_data)                  │
│                                                              │
│    # 3. Log progress                                        │
│    await self.log(state["run_id"], "INFO", "Done")          │
│                                                              │
│    # 4. Update state                                        │
│    state["output_uri"] = result                             │
│    state["metadata"]["agent_info"] = {...}                  │
│                                                              │
│    # 5. Return updated state                                │
│    return state                                             │
└──────────────────────────────────────────────────────────────┘
```

---

## Technology Stack

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend                              │
│  - React 18                                                 │
│  - TypeScript                                               │
│  - Vite                                                     │
│  - TailwindCSS                                              │
│  - React Router                                             │
│  - TanStack Query                                           │
│  - Axios                                                    │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                        Backend                               │
│  - Python 3.10                                              │
│  - FastAPI                                                  │
│  - LangChain                                                │
│  - LangGraph                                                │
│  - SQLAlchemy                                               │
│  - Alembic                                                  │
│  - Pydantic                                                 │
│  - Pandas                                                   │
│  - Scikit-learn                                             │
│  - XGBoost                                                  │
│  - LightGBM                                                 │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                      Infrastructure                          │
│  - Docker                                                   │
│  - Docker Compose                                           │
│  - PostgreSQL 15                                            │
│  - Redis 7                                                  │
│  - MinIO                                                    │
│  - Ollama                                                   │
│  - Prometheus                                               │
│  - Grafana                                                  │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                         Cloud                                │
│  - Azure Container Instances                                │
│  - Azure Static Web Apps                                    │
│  - Azure Database for PostgreSQL                            │
│  - Azure Cache for Redis                                    │
│  - Azure Blob Storage                                       │
│  - Terraform                                                │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                        CI/CD                                 │
│  - GitHub Actions                                           │
│  - Docker Hub                                               │
│  - Codecov                                                  │
└─────────────────────────────────────────────────────────────┘
```

---

This architecture provides:
- ✅ Scalability
- ✅ Maintainability
- ✅ Observability
- ✅ Reliability
- ✅ Security
- ✅ Performance
