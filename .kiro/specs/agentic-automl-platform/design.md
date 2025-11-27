# Design Document: Agentic AutoML Platform

## Overview

The Agentic AutoML Platform is a no-code, end-to-end machine learning system that automates the entire ML pipeline from problem understanding to model deployment. The platform leverages LangGraph for orchestration, LangChain for agent implementation, and Ollama for local LLM inference. The system is designed to be fully dynamic, extensible, and production-ready with CI/CD integration.

### Key Design Principles

1. **Agent-Based Architecture**: Each stage of the ML pipeline is handled by a specialized agent
2. **LLM-Powered Intelligence**: All decision-making uses local LLMs via Ollama
3. **Stateful Orchestration**: LangGraph manages workflow state and agent coordination
4. **API-First Design**: All functionality exposed via RESTful APIs
5. **Artifact-Centric**: All outputs stored as versioned artifacts with run_id tracking
6. **Dynamic Configuration**: Plugin-based architecture for extensibility
7. **Production-Ready**: Built-in monitoring, error handling, and CI/CD support

## Architecture

### High-Level System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Frontend (React)                         │
│                    (No Streamlit - Modern SPA)                   │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTPS/REST
┌────────────────────────────▼────────────────────────────────────┐
│                      API Gateway (FastAPI)                       │
│              Authentication, Rate Limiting, Routing              │
└────────────────────────────┬────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                    Orchestrator (LangGraph)                      │
│           State Management, Agent Coordination, Retry            │
└─────┬──────┬──────┬──────┬──────┬──────┬──────┬────────────────┘
      │      │      │      │      │      │      │
      ▼      ▼      ▼      ▼      ▼      ▼      ▼
   ┌────┐ ┌────┐ ┌────┐ ┌────┐ ┌────┐ ┌────┐ ┌────┐
   │ PS │ │Data│ │Prep│ │Feat│ │Train│ │Eval│ │Deploy│
   │Agent│ │Agent│ │Agent│ │Agent│ │Agent│ │Agent│ │Agent│
   └────┘ └────┘ └────┘ └────┘ └────┘ └────┘ └────┘
      │      │      │      │      │      │      │
      └──────┴──────┴──────┴──────┴──────┴──────┘
                             │
                ┌────────────▼────────────┐
                │   LLM Layer (Ollama)    │
                │  LangChain Integration  │
                └────────────┬────────────┘
                             │
      ┌──────────────────────┼──────────────────────┐
      ▼                      ▼                      ▼
┌──────────┐          ┌──────────┐          ┌──────────┐
│ Storage  │          │ Database │          │ Message  │
│ (S3/Min  │          │ (Postgre │          │ Queue    │
│  IO)     │          │  SQL)    │          │ (Redis)  │
└──────────┘          └──────────┘          └──────────┘
```


### Technology Stack

**Backend:**
- **FastAPI**: REST API framework with automatic OpenAPI documentation
- **LangGraph**: Stateful multi-agent orchestration
- **LangChain**: Agent framework and LLM integration
- **Ollama**: Local LLM runtime (models: llama2, mistral, codellama)
- **Azure PostgreSQL**: Metadata, run history, and configuration storage
- **Azure Redis Cache**: Message queue and caching
- **Azure Blob Storage**: Artifact storage (datasets, models, reports)

**ML/Data Processing:**
- **Pandas/Polars**: Data manipulation
- **Scikit-learn**: Preprocessing and classical ML
- **XGBoost/LightGBM/CatBoost**: Gradient boosting models
- **AutoGluon**: AutoML framework
- **SHAP/LIME**: Model explainability
- **SDV**: Synthetic data generation
- **Kaggle API**: Dataset search and download
- **HuggingFace Datasets**: Dataset search and loading
- **UCI ML Repository**: Dataset access

**Frontend:**
- **React**: Modern SPA framework
- **TypeScript**: Type-safe development
- **TanStack Query**: Data fetching and caching
- **Tailwind CSS**: Styling
- **Recharts/Plotly**: Visualization
- **Axios**: HTTP client

**DevOps:**
- **Docker**: Containerization
- **Docker Compose**: Local development
- **GitHub Actions**: CI/CD pipeline
- **Pytest**: Testing framework
- **Black/Ruff**: Code formatting and linting
- **Pre-commit**: Git hooks

## Components and Interfaces

### 1. Orchestrator Component

**Purpose**: Central coordinator managing workflow execution, state persistence, and agent communication.

**Implementation**: LangGraph StateGraph with custom nodes for each agent.

**Key Classes:**

```python
class WorkflowState(TypedDict):
    run_id: str
    user_id: str
    status: str  # in_progress, completed, failed, needs_user_input
    current_agent: str
    problem_statement: Optional[str]
    task_type: Optional[str]
    domain: Optional[str]
    dataset_uri: Optional[str]
    train_uri: Optional[str]
    test_uri: Optional[str]
    model_uri: Optional[str]
    evaluation: Optional[Dict]
    deployment: Optional[Dict]
    artifacts: Dict[str, str]
    errors: List[str]
    preferences: Dict[str, Any]
    metadata: Dict[str, Any]

class Orchestrator:
    def __init__(self, llm, storage, db):
        self.graph = self._build_graph()
        self.llm = llm
        self.storage = storage
        self.db = db
    
    def _build_graph(self) -> StateGraph:
        # Define LangGraph workflow
        pass
    
    async def execute_run(self, run_config: Dict) -> WorkflowState:
        # Execute complete workflow
        pass
    
    async def resume_run(self, run_id: str) -> WorkflowState:
        # Resume from checkpoint
        pass
```

**Agent Communication Protocol:**
- All agents receive `WorkflowState` as input
- All agents return updated `WorkflowState`
- Agents store artifacts in object storage and update URIs in state
- Orchestrator persists state after each agent execution

### 2. Problem Statement Agent

**Purpose**: Parse user problem statements or generate options using LLM reasoning.

**LangChain Components:**
- Custom prompt templates for PS parsing and generation
- Output parsers for structured extraction
- Tool integration for domain knowledge lookup

**Key Implementation:**

```python
class ProblemStatementAgent:
    def __init__(self, llm: BaseLLM):
        self.llm = llm
        self.parse_chain = self._create_parse_chain()
        self.generate_chain = self._create_generate_chain()
    
    def _create_parse_chain(self) -> LLMChain:
        prompt = PromptTemplate(
            template="""Analyze this problem statement and extract:
            - Task type (classification, regression, time-series, NLP, CV)
            - Domain (finance, healthcare, e-commerce, etc.)
            - Target variable
            - Key entities and keywords
            - Constraints (latency, budget, etc.)
            
            Problem: {problem_statement}
            
            Output as JSON.""",
            input_variables=["problem_statement"]
        )
        return LLMChain(llm=self.llm, prompt=prompt)
    
    async def parse(self, state: WorkflowState) -> WorkflowState:
        result = await self.parse_chain.arun(
            problem_statement=state["problem_statement"]
        )
        parsed = json.loads(result)
        
        state["task_type"] = parsed["task_type"]
        state["domain"] = parsed["domain"]
        state["metadata"]["target"] = parsed["target"]
        state["metadata"]["keywords"] = parsed["keywords"]
        
        return state
    
    async def generate(self, state: WorkflowState) -> WorkflowState:
        # Generate PS options when user doesn't provide one
        pass
```

**Endpoints:**
- `POST /api/v1/ps/parse` - Parse problem statement
- `POST /api/v1/ps/generate` - Generate PS options

### 3. Data Collection Agent

**Purpose**: Search Kaggle, HuggingFace, and UCI for datasets; rank and select best match.

**Integration Strategy:**

```python
class DataCollectionAgent:
    def __init__(self, llm: BaseLLM, storage: Storage):
        self.llm = llm
        self.storage = storage
        self.kaggle_client = KaggleAPI()
        self.hf_client = HuggingFaceDatasets()
        self.uci_client = UCIRepository()
        self.synthetic_generator = SyntheticDataGenerator()
    
    async def search_datasets(self, keywords: List[str], 
                             task_type: str) -> List[DatasetCandidate]:
        # Parallel search across all sources
        results = await asyncio.gather(
            self._search_kaggle(keywords),
            self._search_huggingface(keywords, task_type),
            self._search_uci(keywords)
        )
        
        candidates = self._merge_and_rank(results)
        return candidates
    
    async def _search_kaggle(self, keywords: List[str]) -> List[Dict]:
        # Use Kaggle API to search datasets
        query = " ".join(keywords)
        datasets = self.kaggle_client.dataset_list(search=query)
        return [self._parse_kaggle_metadata(ds) for ds in datasets[:10]]
    
    async def _search_huggingface(self, keywords: List[str], 
                                  task_type: str) -> List[Dict]:
        # Use HuggingFace datasets library
        from datasets import list_datasets
        all_datasets = list_datasets()
        
        # Filter by keywords and task type
        filtered = self._filter_hf_datasets(all_datasets, keywords, task_type)
        return [self._parse_hf_metadata(ds) for ds in filtered[:10]]
    
    async def _search_uci(self, keywords: List[str]) -> List[Dict]:
        # Scrape UCI repository or use cached index
        datasets = self.uci_client.search(keywords)
        return [self._parse_uci_metadata(ds) for ds in datasets[:10]]
    
    def _merge_and_rank(self, results: List[List[Dict]]) -> List[DatasetCandidate]:
        # Use LLM to rank datasets based on quality, relevance, license
        all_candidates = [item for sublist in results for item in sublist]
        
        ranking_prompt = f"""Rank these datasets for the ML task:
        Candidates: {json.dumps(all_candidates, indent=2)}
        
        Consider: schema match, size, license, quality, recency
        Return top 5 with scores."""
        
        ranked = self.llm.predict(ranking_prompt)
        return self._parse_ranking(ranked)
    
    async def download_dataset(self, candidate: DatasetCandidate, 
                              run_id: str) -> str:
        if candidate.source == "kaggle":
            return await self._download_kaggle(candidate, run_id)
        elif candidate.source == "huggingface":
            return await self._download_hf(candidate, run_id)
        elif candidate.source == "uci":
            return await self._download_uci(candidate, run_id)
    
    async def generate_synthetic(self, schema_hint: Dict, 
                                run_id: str) -> str:
        # Use SDV to generate synthetic data
        return await self.synthetic_generator.generate(schema_hint, run_id)
```

**Dataset Ranking Criteria:**
1. Schema compatibility (features match problem requirements)
2. Dataset size (meets minimum row requirements)
3. License compatibility (allowlist check)
4. Data quality score (completeness, consistency)
5. Recency (prefer newer datasets)
6. Community rating (Kaggle votes, HF downloads)

**Endpoints:**
- `POST /api/v1/data/search` - Search datasets
- `POST /api/v1/data/download` - Download selected dataset
- `POST /api/v1/data/synthetic` - Generate synthetic data

### 4. Data Preprocessing Agent

**Purpose**: Clean, transform, and split data for training.

**Key Implementation:**

```python
class PreprocessingAgent:
    def __init__(self, llm: BaseLLM, storage: Storage):
        self.llm = llm
        self.storage = storage
    
    async def preprocess(self, state: WorkflowState) -> WorkflowState:
        df = self._load_dataset(state["dataset_uri"])
        
        # LLM decides preprocessing strategy
        strategy = await self._determine_strategy(df, state["task_type"])
        
        # Apply transformations
        df_clean = self._handle_missing(df, strategy["missing"])
        df_encoded = self._encode_categorical(df_clean, strategy["encoding"])
        df_scaled = self._scale_features(df_encoded, strategy["scaling"])
        
        # Handle imbalance for classification
        if state["task_type"] == "classification":
            df_balanced = self._handle_imbalance(df_scaled, strategy["imbalance"])
        else:
            df_balanced = df_scaled
        
        # Split data
        train, test = self._split_data(df_balanced, strategy["split"])
        
        # Save artifacts
        train_uri = self.storage.save_dataframe(train, state["run_id"], "train.parquet")
        test_uri = self.storage.save_dataframe(test, state["run_id"], "test.parquet")
        transformer_uri = self.storage.save_transformer(self.transformer, state["run_id"])
        
        state["train_uri"] = train_uri
        state["test_uri"] = test_uri
        state["artifacts"]["transformer"] = transformer_uri
        
        return state
    
    async def _determine_strategy(self, df: pd.DataFrame, 
                                  task_type: str) -> Dict:
        # Use LLM to analyze data and recommend strategy
        data_profile = self._profile_data(df)
        
        prompt = f"""Analyze this dataset and recommend preprocessing:
        Profile: {json.dumps(data_profile, indent=2)}
        Task: {task_type}
        
        Recommend:
        - Missing value strategy (median, mode, knn, drop)
        - Categorical encoding (onehot, target, ordinal)
        - Scaling method (standard, minmax, robust, none)
        - Imbalance handling (smote, adasyn, undersample, none)
        - Split method (stratified, random, time-based)
        
        Return as JSON."""
        
        result = await self.llm.apredict(prompt)
        return json.loads(result)
```

**Preprocessing Pipeline:**
1. Data profiling (types, missing %, cardinality, distributions)
2. LLM-based strategy recommendation
3. Missing value imputation
4. Categorical encoding
5. Feature scaling
6. Imbalance handling (classification only)
7. Train/test split with stratification
8. Transformer serialization

**Endpoints:**
- `POST /api/v1/prep/run` - Execute preprocessing

### 5. Feature Engineering Agent

**Purpose**: Create derived features to improve model performance.

**Key Implementation:**

```python
class FeatureEngineeringAgent:
    def __init__(self, llm: BaseLLM, storage: Storage):
        self.llm = llm
        self.storage = storage
    
    async def engineer_features(self, state: WorkflowState) -> WorkflowState:
        train = self._load_dataframe(state["train_uri"])
        test = self._load_dataframe(state["test_uri"])
        
        # LLM suggests feature engineering strategies
        strategies = await self._suggest_features(train, state)
        
        # Apply feature engineering
        train_fe = self._apply_strategies(train, strategies)
        test_fe = self._apply_strategies(test, strategies)
        
        # Feature selection
        selected_features = self._select_features(train_fe, state["metadata"]["target"])
        train_final = train_fe[selected_features]
        test_final = test_fe[selected_features]
        
        # Update artifacts
        train_uri = self.storage.save_dataframe(train_final, state["run_id"], "train_fe.parquet")
        test_uri = self.storage.save_dataframe(test_final, state["run_id"], "test_fe.parquet")
        
        state["train_uri"] = train_uri
        state["test_uri"] = test_uri
        state["metadata"]["engineered_features"] = strategies
        
        return state
    
    def _apply_strategies(self, df: pd.DataFrame, strategies: List[str]) -> pd.DataFrame:
        for strategy in strategies:
            if strategy == "polynomial":
                df = self._create_polynomial_features(df)
            elif strategy == "interactions":
                df = self._create_interactions(df)
            elif strategy == "temporal":
                df = self._create_temporal_features(df)
            elif strategy == "aggregations":
                df = self._create_aggregations(df)
        return df
```

**Feature Engineering Strategies:**
- Polynomial features (degree 2-3)
- Interaction terms between important features
- Temporal features (day, month, year, day_of_week, is_weekend)
- Aggregations (mean, std, min, max by groups)
- Text embeddings (TF-IDF, sentence transformers)
- Image features (pre-trained CNN embeddings)

### 6. Model Training Agent

**Purpose**: Train multiple models using AutoML and select the best performer.

**Key Implementation:**

```python
class ModelTrainingAgent:
    def __init__(self, llm: BaseLLM, storage: Storage):
        self.llm = llm
        self.storage = storage
    
    async def train_models(self, state: WorkflowState) -> WorkflowState:
        train = self._load_dataframe(state["train_uri"])
        target = state["metadata"]["target"]
        task_type = state["task_type"]
        
        # LLM selects candidate algorithms
        algorithms = await self._select_algorithms(state)
        
        # Use AutoGluon for AutoML
        predictor = self._train_with_autogluon(
            train, target, task_type, algorithms, state["preferences"]
        )
        
        # Get leaderboard
        leaderboard = predictor.leaderboard()
        
        # Save best model
        model_uri = self.storage.save_model(predictor, state["run_id"])
        
        state["model_uri"] = model_uri
        state["metadata"]["leaderboard"] = leaderboard.to_dict()
        state["metadata"]["best_model"] = leaderboard.iloc[0]["model"]
        
        return state
    
    async def _select_algorithms(self, state: WorkflowState) -> List[str]:
        prompt = f"""Select ML algorithms for this task:
        Task Type: {state['task_type']}
        Domain: {state['domain']}
        Dataset Size: {state['metadata'].get('n_rows', 'unknown')}
        Features: {state['metadata'].get('n_features', 'unknown')}
        Budget: {state['preferences'].get('training_budget_minutes', 20)} minutes
        
        Choose from: XGBoost, LightGBM, CatBoost, RandomForest, 
        LogisticRegression, LinearRegression, NeuralNetwork, SVM
        
        Return top 5 as JSON list."""
        
        result = await self.llm.apredict(prompt)
        return json.loads(result)
    
    def _train_with_autogluon(self, train: pd.DataFrame, target: str,
                             task_type: str, algorithms: List[str],
                             preferences: Dict) -> TabularPredictor:
        from autogluon.tabular import TabularPredictor
        
        predictor = TabularPredictor(
            label=target,
            problem_type=task_type,
            eval_metric=preferences.get("primary_metric", "auto")
        )
        
        predictor.fit(
            train,
            time_limit=preferences.get("training_budget_minutes", 20) * 60,
            presets="best_quality",
            hyperparameters={algo: {} for algo in algorithms}
        )
        
        return predictor
```

**Model Selection Strategy:**
- Task type determines algorithm shortlist
- Dataset size influences complexity (avoid deep learning for small data)
- Domain knowledge (e.g., tree models for tabular, transformers for NLP)
- Budget constraints limit hyperparameter search space
- Ensemble models created automatically by AutoGluon

**Endpoints:**
- `POST /api/v1/train/automl` - Train models with AutoML

### 7. Evaluation Agent

**Purpose**: Evaluate model performance, generate explanations, and create model card.

**Key Implementation:**

```python
class EvaluationAgent:
    def __init__(self, llm: BaseLLM, storage: Storage):
        self.llm = llm
        self.storage = storage
    
    async def evaluate(self, state: WorkflowState) -> WorkflowState:
        test = self._load_dataframe(state["test_uri"])
        predictor = self._load_model(state["model_uri"])
        target = state["metadata"]["target"]
        
        # Generate predictions
        y_true = test[target]
        y_pred = predictor.predict(test.drop(columns=[target]))
        
        # Compute metrics
        metrics = self._compute_metrics(y_true, y_pred, state["task_type"])
        
        # Generate visualizations
        plots = self._generate_plots(y_true, y_pred, state["task_type"], state["run_id"])
        
        # SHAP explanations
        shap_plots = self._generate_shap(predictor, test, state["run_id"])
        
        # LLM interprets results and generates model card
        model_card = await self._generate_model_card(state, metrics)
        
        # Save artifacts
        state["evaluation"] = metrics
        state["artifacts"]["plots"] = plots
        state["artifacts"]["shap"] = shap_plots
        state["artifacts"]["model_card"] = model_card
        
        return state
    
    def _compute_metrics(self, y_true, y_pred, task_type: str) -> Dict:
        if task_type == "classification":
            from sklearn.metrics import (
                accuracy_score, f1_score, roc_auc_score,
                precision_score, recall_score, confusion_matrix
            )
            return {
                "accuracy": accuracy_score(y_true, y_pred),
                "f1": f1_score(y_true, y_pred, average="weighted"),
                "precision": precision_score(y_true, y_pred, average="weighted"),
                "recall": recall_score(y_true, y_pred, average="weighted"),
                "roc_auc": roc_auc_score(y_true, y_pred, average="weighted"),
                "confusion_matrix": confusion_matrix(y_true, y_pred).tolist()
            }
        else:  # regression
            from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
            return {
                "rmse": mean_squared_error(y_true, y_pred, squared=False),
                "mae": mean_absolute_error(y_true, y_pred),
                "r2": r2_score(y_true, y_pred)
            }
    
    async def _generate_model_card(self, state: WorkflowState, 
                                   metrics: Dict) -> str:
        prompt = f"""Generate a comprehensive model card:
        
        Problem: {state['problem_statement']}
        Task: {state['task_type']}
        Domain: {state['domain']}
        Best Model: {state['metadata']['best_model']}
        Metrics: {json.dumps(metrics, indent=2)}
        
        Include:
        1. Model Overview
        2. Intended Use
        3. Performance Metrics
        4. Limitations and Biases
        5. Training Details
        6. Ethical Considerations
        
        Format as Markdown."""
        
        model_card = await self.llm.apredict(prompt)
        card_uri = self.storage.save_text(model_card, state["run_id"], "model_card.md")
        return card_uri
```

**Evaluation Components:**
- Metrics computation (task-specific)
- Confusion matrix, ROC curve, PR curve (classification)
- Residual plots, actual vs predicted (regression)
- SHAP summary plots for feature importance
- Calibration plots for probability predictions
- Bias detection across sensitive attributes
- LLM-generated model card with interpretations

**Endpoints:**
- `POST /api/v1/eval/run` - Evaluate model

### 8. Deployment Agent

**Purpose**: Package model as API endpoint with documentation.

**Key Implementation:**

```python
class DeploymentAgent:
    def __init__(self, llm: BaseLLM, storage: Storage):
        self.llm = llm
        self.storage = storage
    
    async def deploy(self, state: WorkflowState) -> WorkflowState:
        if not state["preferences"].get("deploy", False):
            state["deployment"] = {"status": "skipped"}
            return state
        
        # Generate FastAPI app code
        app_code = await self._generate_api_code(state)
        
        # Generate Dockerfile
        dockerfile = self._generate_dockerfile(state)
        
        # Generate requirements.txt
        requirements = self._generate_requirements(state)
        
        # Save deployment artifacts
        deployment_dir = f"deployments/{state['run_id']}"
        self.storage.save_text(app_code, state["run_id"], f"{deployment_dir}/app.py")
        self.storage.save_text(dockerfile, state["run_id"], f"{deployment_dir}/Dockerfile")
        self.storage.save_text(requirements, state["run_id"], f"{deployment_dir}/requirements.txt")
        
        # Build and deploy container
        endpoint_url = await self._deploy_container(state, deployment_dir)
        
        state["deployment"] = {
            "status": "deployed",
            "endpoint_url": endpoint_url,
            "swagger_url": f"{endpoint_url}/docs"
        }
        
        return state
    
    async def _generate_api_code(self, state: WorkflowState) -> str:
        prompt = f"""Generate FastAPI code for model serving:
        
        Model: {state['metadata']['best_model']}
        Task: {state['task_type']}
        Features: {state['metadata'].get('feature_names', [])}
        
        Include:
        - Pydantic models for request/response
        - /predict endpoint
        - /health endpoint
        - Input validation
        - Error handling
        
        Return complete Python code."""
        
        code = await self.llm.apredict(prompt)
        return code
    
    def _generate_dockerfile(self, state: WorkflowState) -> str:
        return f"""FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY model.pkl .
COPY transformer.joblib .

EXPOSE 8000

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
"""
```

**Deployment Options:**
- **Azure Container Instances** (Primary)
- **Azure Kubernetes Service (AKS)** (Production)
- **Azure Container Apps** (Serverless option)
- Local Docker container (Development)
- Kubernetes cluster (Self-hosted)

**Generated API Structure:**
```python
# Generated app.py structure
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="ML Model API")

class PredictionRequest(BaseModel):
    # Dynamic fields based on features
    pass

class PredictionResponse(BaseModel):
    prediction: float
    confidence: float

@app.post("/predict")
async def predict(request: PredictionRequest):
    # Load model and make prediction
    pass

@app.get("/health")
async def health():
    return {"status": "healthy"}
```

**Endpoints:**
- `POST /api/v1/deploy/run` - Deploy model

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Problem Statement Agent Properties

**Property 1: Problem statement parsing completeness**
*For any* valid natural language problem statement, parsing should extract all required fields: task_type, domain, target_variable, keywords, and constraints
**Validates: Requirements 1.1**

**Property 2: Task type classification validity**
*For any* problem statement, the classified task type should be one of: classification, regression, time-series, NLP, or computer vision
**Validates: Requirements 1.2**

**Property 3: Problem statement generation produces multiple options**
*For any* domain and goal specification, the system should generate at least 2 problem statement options
**Validates: Requirements 1.3**

**Property 4: Structured plan completeness**
*For any* problem statement, the generated plan should contain all required fields: modalities, data_sources, candidate_models, and evaluation_metrics
**Validates: Requirements 1.4**

**Property 5: Ambiguity detection triggers clarification**
*For any* ambiguous problem statement (missing task type or target), the system should request user clarification
**Validates: Requirements 1.5**

### Data Collection Agent Properties

**Property 6: Parallel data source querying**
*For any* data search request, all three sources (Kaggle, HuggingFace, UCI) should be queried concurrently
**Validates: Requirements 2.4**

**Property 7: Dataset ranking consistency**
*For any* set of candidate datasets, ranking by quality score should produce a deterministic ordering where higher quality scores rank first
**Validates: Requirements 2.5**

**Property 8: Dataset metadata completeness**
*For any* dataset suggestion, the metadata should include: source, size, features, license, and quality_score
**Validates: Requirements 2.6**

**Property 9: Dataset validation before selection**
*For any* dataset candidate, schema validation and label suitability checks should be performed before final selection
**Validates: Requirements 2.9**

**Property 10: Dataset storage with complete metadata**
*For any* downloaded dataset, the stored artifact should include: source, license, quality_metrics, and download_timestamp
**Validates: Requirements 2.10**

**Property 11: Synthetic data generation fallback**
*For any* search that returns zero suitable datasets, synthetic data generation should be triggered
**Validates: Requirements 2.8**

**Property 12: API authentication handling**
*For any* data source request with invalid credentials, the system should return an authentication error without crashing
**Validates: Requirements 2.12**

### Data Preprocessing Agent Properties

**Property 13: Missing value handling completeness**
*For any* dataset with missing values, all missing values should be imputed using an appropriate strategy (median, mode, or KNN)
**Validates: Requirements 3.1**

**Property 14: Categorical encoding based on cardinality**
*For any* categorical feature, if cardinality > 10 then target encoding should be used, otherwise one-hot encoding
**Validates: Requirements 3.2**

**Property 15: Feature scaling application**
*For any* numeric feature, scaling should be applied using one of: standard, minmax, or robust scaling
**Validates: Requirements 3.3**

**Property 16: Class imbalance handling**
*For any* classification dataset where minority class < 30% of majority class, balancing techniques (SMOTE/ADASYN) should be applied
**Validates: Requirements 3.4**

**Property 17: Stratified train/test split**
*For any* classification dataset, the train/test split should maintain class distribution within 5% of original distribution
**Validates: Requirements 3.5**

**Property 18: Data leakage detection**
*For any* dataset with target-correlated features (correlation > 0.95), data leakage should be detected and flagged
**Validates: Requirements 3.6**

**Property 19: Preprocessing report generation**
*For any* preprocessing run, a report should be generated containing summary statistics and list of transformations applied
**Validates: Requirements 3.7**

### Feature Engineering Agent Properties

**Property 20: Interaction feature generation**
*For any* dataset with numeric features, interaction features should be generated for top-k most important feature pairs
**Validates: Requirements 4.1**

**Property 21: Text embedding creation**
*For any* dataset with text columns, embeddings should be created using an appropriate model (TF-IDF or sentence transformers)
**Validates: Requirements 4.2**

**Property 22: Image feature extraction**
*For any* dataset with image columns, features should be extracted using a pre-trained CNN model
**Validates: Requirements 4.3**

**Property 23: Feature selection reduces dimensionality**
*For any* dataset after feature engineering, feature selection should remove at least 10% of low-importance features
**Validates: Requirements 4.4**

**Property 24: Temporal feature creation**
*For any* dataset with datetime columns, temporal features (day, month, year, day_of_week, is_weekend) should be created
**Validates: Requirements 4.5**

### Model Training Agent Properties

**Property 25: Algorithm selection based on task type**
*For any* classification task, only classification algorithms should be selected; for regression, only regression algorithms
**Validates: Requirements 5.1**

**Property 26: Hyperparameter optimization improves performance**
*For any* model, the hyperparameter-optimized version should perform at least as well as the default configuration
**Validates: Requirements 5.2**

**Property 27: Training respects time budget**
*For any* training run with time budget T minutes, training should complete within T + 10% minutes
**Validates: Requirements 5.3**

**Property 28: Ensemble creation when beneficial**
*For any* set of models where ensemble performance > best individual model performance, an ensemble should be created
**Validates: Requirements 5.4**

**Property 29: Early stopping prevents overfitting**
*For any* model with early stopping enabled, validation performance should not degrade by more than 5% from best checkpoint
**Validates: Requirements 5.5**

**Property 30: Leaderboard ranking correctness**
*For any* set of trained models, the leaderboard should rank models in descending order by the specified primary metric
**Validates: Requirements 5.6**

**Property 31: Best model persistence with versioning**
*For any* training run, the best model should be saved with a unique version identifier (run_id + timestamp)
**Validates: Requirements 5.7**

### Evaluation Agent Properties

**Property 32: Task-appropriate metrics computation**
*For any* classification task, metrics should include: accuracy, F1, precision, recall, ROC-AUC; for regression: RMSE, MAE, R²
**Validates: Requirements 6.1**

**Property 33: Visualization generation completeness**
*For any* classification model, visualizations should include: confusion_matrix, roc_curve, and pr_curve
**Validates: Requirements 6.2**

**Property 34: Model explainability with SHAP**
*For any* trained model, SHAP values should be computed and summary plots generated
**Validates: Requirements 6.3**

**Property 35: Bias detection across sensitive attributes**
*For any* dataset with sensitive attributes (age, gender, race), bias metrics should be computed across these attributes
**Validates: Requirements 6.4**

**Property 36: Model calibration assessment**
*For any* probabilistic classifier, calibration should be assessed and calibration plots generated
**Validates: Requirements 6.5**

**Property 37: Model card generation completeness**
*For any* trained model, the model card should include sections: overview, intended_use, performance_metrics, limitations, training_details, ethical_considerations
**Validates: Requirements 6.6**

**Property 38: Business rule application in model recommendation**
*For any* fraud detection task, the recommended model should prioritize recall over precision
**Validates: Requirements 6.7**

### Deployment Agent Properties

**Property 39: FastAPI code generation validity**
*For any* model deployment request, the generated FastAPI code should be syntactically valid Python
**Validates: Requirements 7.1**

**Property 40: Input validation schema matches training data**
*For any* deployed model, the input validation schema should match the feature names and types from training data
**Validates: Requirements 7.2**

**Property 41: OpenAPI documentation generation**
*For any* deployed model, OpenAPI documentation should be automatically generated and accessible at /docs endpoint
**Validates: Requirements 7.3**

**Property 42: Dockerfile generation validity**
*For any* deployment request, the generated Dockerfile should be valid and buildable
**Validates: Requirements 7.4**

**Property 43: Deployment endpoint accessibility**
*For any* successful deployment, the returned endpoint URL should be accessible and respond to health checks within 60 seconds
**Validates: Requirements 7.6**

**Property 44: Health and prediction endpoints implementation**
*For any* deployed model, both /health and /predict endpoints should be implemented and functional
**Validates: Requirements 7.7**

### Orchestrator Properties

**Property 45: Unique run_id generation**
*For any* two pipeline executions, their run_ids should be unique
**Validates: Requirements 8.2**

**Property 46: State persistence at agent transitions**
*For any* agent execution, workflow state should be persisted before transitioning to the next agent
**Validates: Requirements 8.3**

**Property 47: Retry logic with exponential backoff**
*For any* failed agent task, retry attempts should occur with exponentially increasing delays: 2^n seconds for attempt n
**Validates: Requirements 8.4**

**Property 48: Rollback to previous states**
*For any* workflow state checkpoint, the system should be able to restore to that exact state
**Validates: Requirements 8.5**

**Property 49: Artifact association with run_id**
*For any* artifact (dataset, model, report), it should be associated with exactly one run_id
**Validates: Requirements 8.6**

**Property 50: Workflow status tracking accuracy**
*For any* workflow, the status should accurately reflect current state: in_progress, completed, failed, or needs_user_input
**Validates: Requirements 8.7**

### LLM Integration Properties

**Property 51: Ollama integration for inference**
*For any* LLM inference request, Ollama should be used as the inference engine
**Validates: Requirements 9.1**

**Property 52: Configurable LLM model support**
*For any* supported Ollama model (llama2, mistral, codellama), the system should be able to switch models via configuration
**Validates: Requirements 9.4**

**Property 53: Self-review loop implementation**
*For any* agent output, the agent should perform a self-review and flag potential issues
**Validates: Requirements 9.5**

**Property 54: LLM-based reasoning for decisions**
*For any* model selection, evaluation interpretation, or deployment decision, LLM reasoning should be used and logged
**Validates: Requirements 9.6**

### Monitoring and Governance Properties

**Property 55: Drift monitoring setup for deployed models**
*For any* deployed model, drift monitoring should be configured with a specified frequency
**Validates: Requirements 10.1**

**Property 56: PSI computation for drift detection**
*For any* deployed model receiving new data, Population Stability Index (PSI) should be computed to detect feature drift
**Validates: Requirements 10.2**

**Property 57: PII detection in input data**
*For any* input data containing PII patterns (email, phone, SSN), PII should be detected and flagged
**Validates: Requirements 10.3**

**Property 58: Alert sending when thresholds exceeded**
*For any* monitoring metric exceeding configured threshold, an alert should be sent via configured channels
**Validates: Requirements 10.4**

**Property 59: Monitoring dashboard displays correct metrics**
*For any* deployed model, the monitoring dashboard should display: prediction_volume, latency, and drift_metrics
**Validates: Requirements 10.5**

### API and Frontend Properties

**Property 60: RESTful API endpoint completeness**
*For any* agent operation, a corresponding RESTful API endpoint should exist
**Validates: Requirements 11.1**

**Property 61: Authentication and authorization enforcement**
*For any* API request without valid authentication, the request should be rejected with 401 status
**Validates: Requirements 11.2**

**Property 62: Real-time progress updates**
*For any* active workflow, progress updates should be pushed to the frontend at least every 5 seconds
**Validates: Requirements 11.4**

**Property 63: Artifact download functionality**
*For any* completed run, all artifacts (models, reports, plots) should be downloadable from the frontend
**Validates: Requirements 11.5**

**Property 64: Run history dashboard accuracy**
*For any* user, the dashboard should display all their runs with accurate status and performance metrics
**Validates: Requirements 11.6**

### Configuration and Extensibility Properties

**Property 65: Configuration loading from files**
*For any* valid YAML or JSON configuration file, the system should load and apply the configuration at startup
**Validates: Requirements 13.1**

**Property 66: Plugin architecture for algorithms**
*For any* custom algorithm plugin implementing the AlgorithmPlugin interface, the system should be able to register and use it
**Validates: Requirements 13.2**

**Property 67: Custom data source registration**
*For any* custom data source plugin implementing the DataSourcePlugin interface, the system should be able to register and use it
**Validates: Requirements 13.3**

**Property 68: Custom preprocessing strategy support**
*For any* custom preprocessing strategy plugin, the system should be able to register and apply it
**Validates: Requirements 13.4**

**Property 69: Multiple deployment target support**
*For any* deployment target (Azure, AWS, local), the system should be able to deploy models using the appropriate adapter
**Validates: Requirements 13.5**

**Property 70: Configuration validation at startup**
*For any* invalid configuration file, the system should fail at startup with a clear error message indicating the validation issue
**Validates: Requirements 13.6**

### Error Handling Properties

**Property 71: Error logging with context**
*For any* agent error, the log should include: agent_name, error_type, error_message, run_id, and timestamp
**Validates: Requirements 14.1**

**Property 72: User-friendly error messages**
*For any* error returned to users, the message should not expose internal implementation details (stack traces, file paths)
**Validates: Requirements 14.2**

**Property 73: Workflow pause for user input**
*For any* situation requiring user input, the workflow should pause and set status to needs_user_input
**Validates: Requirements 14.3**

**Property 74: Graceful degradation for optional features**
*For any* optional feature failure (e.g., SHAP computation), the workflow should continue with a warning rather than failing
**Validates: Requirements 14.4**

**Property 75: Error resolution suggestions**
*For any* common error (authentication failure, dataset not found), the error message should include suggestions for resolution
**Validates: Requirements 14.5**

### Performance and Scalability Properties

**Property 76: Large dataset processing support**
*For any* dataset up to 10GB in size, the system should be able to load and process it without out-of-memory errors
**Validates: Requirements 15.1**

**Property 77: Concurrent run execution**
*For any* N concurrent runs (where N ≤ max_concurrent_runs), all runs should execute without resource conflicts
**Validates: Requirements 15.2**

**Property 78: Resource limit enforcement**
*For any* run exceeding configured resource limits (CPU, memory, time), the run should be terminated gracefully
**Validates: Requirements 15.3, 15.6**

**Property 79: Asynchronous processing for long tasks**
*For any* task taking longer than 30 seconds, the task should be processed asynchronously without blocking the API
**Validates: Requirements 15.4**

**Property 80: Progress updates during lengthy operations**
*For any* operation taking longer than 10 seconds, progress updates should be provided at regular intervals
**Validates: Requirements 15.5**

## Data Models

### Database Schema (PostgreSQL)


```sql
-- Runs table
CREATE TABLE runs (
    run_id UUID PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    status VARCHAR(50) NOT NULL,
    problem_statement TEXT,
    task_type VARCHAR(50),
    domain VARCHAR(100),
    current_agent VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    preferences JSONB,
    metadata JSONB
);

-- Artifacts table
CREATE TABLE artifacts (
    artifact_id UUID PRIMARY KEY,
    run_id UUID REFERENCES runs(run_id),
    artifact_type VARCHAR(100) NOT NULL,
    artifact_uri TEXT NOT NULL,
    size_bytes BIGINT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB
);

-- Datasets table
CREATE TABLE datasets (
    dataset_id UUID PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    source VARCHAR(50) NOT NULL,
    uri TEXT NOT NULL,
    license VARCHAR(100),
    n_rows INTEGER,
    n_features INTEGER,
    quality_score FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB
);

-- Models table
CREATE TABLE models (
    model_id UUID PRIMARY KEY,
    run_id UUID REFERENCES runs(run_id),
    model_name VARCHAR(255) NOT NULL,
    model_type VARCHAR(100) NOT NULL,
    model_uri TEXT NOT NULL,
    metrics JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deployed BOOLEAN DEFAULT FALSE,
    deployment_url TEXT
);

-- Deployments table
CREATE TABLE deployments (
    deployment_id UUID PRIMARY KEY,
    model_id UUID REFERENCES models(model_id),
    endpoint_url TEXT NOT NULL,
    platform VARCHAR(50),
    status VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_health_check TIMESTAMP,
    metadata JSONB
);

-- Agent logs table
CREATE TABLE agent_logs (
    log_id UUID PRIMARY KEY,
    run_id UUID REFERENCES runs(run_id),
    agent_name VARCHAR(100) NOT NULL,
    log_level VARCHAR(20) NOT NULL,
    message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB
);
```

### API Request/Response Models


```python
# Pydantic models for API

class RunRequest(BaseModel):
    user_id: str
    mode: Literal["ps_provided", "ps_generate"]
    problem_statement: Optional[str] = None
    domain: Optional[str] = None
    goal: Optional[str] = None
    preferences: Dict[str, Any] = Field(default_factory=dict)

class RunResponse(BaseModel):
    run_id: str
    status: str
    message: str
    artifacts: Dict[str, str] = Field(default_factory=dict)

class DatasetSearchRequest(BaseModel):
    run_id: str
    keywords: List[str]
    sources: List[str] = ["kaggle", "huggingface", "uci"]
    min_rows: int = 1000
    license_allowlist: List[str] = ["cc-by", "cc-by-sa", "mit", "apache-2.0"]

class DatasetCandidate(BaseModel):
    name: str
    source: str
    uri: str
    license: str
    est_rows: int
    n_features: int
    quality_score: float
    schema: Dict[str, str]

class DatasetSearchResponse(BaseModel):
    candidates: List[DatasetCandidate]
    selected: Optional[DatasetCandidate] = None

class EvaluationResponse(BaseModel):
    run_id: str
    best_model: str
    metrics: Dict[str, float]
    plots: Dict[str, str]
    model_card_uri: str

class DeploymentResponse(BaseModel):
    status: str
    endpoint_url: Optional[str] = None
    swagger_url: Optional[str] = None
    container_image: Optional[str] = None
```

## Error Handling

### Error Categories

1. **User Input Errors** (400)
   - Invalid problem statement
   - Missing required fields
   - Invalid preferences

2. **Data Errors** (404, 422)
   - Dataset not found
   - Invalid dataset format
   - Schema mismatch

3. **Processing Errors** (500)
   - Preprocessing failure
   - Model training failure
   - Out of memory

4. **External Service Errors** (503)
   - Kaggle API unavailable
   - HuggingFace timeout
   - Storage service down

### Error Handling Strategy


```python
class ErrorHandler:
    @staticmethod
    async def handle_agent_error(agent_name: str, error: Exception, 
                                 state: WorkflowState) -> WorkflowState:
        # Log error
        logger.error(f"Agent {agent_name} failed: {str(error)}")
        
        # Update state
        state["errors"].append({
            "agent": agent_name,
            "error": str(error),
            "timestamp": datetime.utcnow().isoformat()
        })
        
        # Retry logic
        retry_count = state["metadata"].get(f"{agent_name}_retries", 0)
        if retry_count < 3:
            state["metadata"][f"{agent_name}_retries"] = retry_count + 1
            await asyncio.sleep(2 ** retry_count)  # Exponential backoff
            return state  # Retry
        
        # Mark as failed after max retries
        state["status"] = "failed"
        return state
    
    @staticmethod
    def create_error_response(error: Exception, status_code: int) -> JSONResponse:
        return JSONResponse(
            status_code=status_code,
            content={
                "error": type(error).__name__,
                "message": str(error),
                "timestamp": datetime.utcnow().isoformat()
            }
        )
```

### Retry Strategy

- **Transient errors**: Retry up to 3 times with exponential backoff
- **Permanent errors**: Fail immediately and notify user
- **Partial failures**: Continue with degraded functionality when possible
- **State checkpointing**: Save state before each agent execution for recovery

## Testing Strategy

### Unit Tests

- Test each agent independently with mocked dependencies
- Test LLM prompt templates with fixed responses
- Test data transformations with sample datasets
- Test API endpoints with pytest fixtures

### Integration Tests

- Test complete workflow end-to-end
- Test agent communication and state transitions
- Test external API integrations (Kaggle, HF, UCI)
- Test database operations and artifact storage

### Performance Tests

- Load testing with concurrent runs
- Memory profiling for large datasets
- Latency testing for API endpoints
- LLM inference benchmarking

### Test Coverage Goals

- Unit test coverage: >80%
- Integration test coverage: >60%
- Critical paths: 100%


```python
# Example test structure

# tests/unit/test_problem_statement_agent.py
@pytest.mark.asyncio
async def test_parse_classification_problem():
    llm = MockLLM(response='{"task_type": "classification", "domain": "finance"}')
    agent = ProblemStatementAgent(llm)
    
    state = {
        "run_id": "test-123",
        "problem_statement": "Predict loan defaults"
    }
    
    result = await agent.parse(state)
    assert result["task_type"] == "classification"
    assert result["domain"] == "finance"

# tests/integration/test_full_workflow.py
@pytest.mark.asyncio
async def test_complete_classification_workflow():
    orchestrator = Orchestrator(llm, storage, db)
    
    config = {
        "user_id": "test-user",
        "mode": "ps_provided",
        "problem_statement": "Predict customer churn",
        "preferences": {"deploy": False}
    }
    
    result = await orchestrator.execute_run(config)
    
    assert result["status"] == "completed"
    assert result["model_uri"] is not None
    assert result["evaluation"] is not None
```

## CI/CD Pipeline

### GitHub Actions Workflow


```yaml
# .github/workflows/ci-cd.yml
name: CI/CD Pipeline

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      - name: Install dependencies
        run: |
          pip install black ruff mypy
      - name: Run linters
        run: |
          black --check .
          ruff check .
          mypy src/

  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: test
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
      redis:
        image: redis:7
        options: >-
          --health-cmd "redis-cli ping"
          --health-interval 10s
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-cov pytest-asyncio
      - name: Run tests
        run: |
          pytest tests/ --cov=src --cov-report=xml
      - name: Upload coverage
        uses: codecov/codecov-action@v3

  build:
    needs: [lint, test]
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Build Docker images
        run: |
          docker build -t automl-backend:${{ github.sha }} -f docker/Dockerfile.backend .
          docker build -t automl-frontend:${{ github.sha }} -f docker/Dockerfile.frontend ./frontend
      - name: Push to registry
        run: |
          echo ${{ secrets.DOCKER_PASSWORD }} | docker login -u ${{ secrets.DOCKER_USERNAME }} --password-stdin
          docker push automl-backend:${{ github.sha }}
          docker push automl-frontend:${{ github.sha }}

  deploy-staging:
    needs: build
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to staging
        run: |
          # Deploy to staging environment
          kubectl set image deployment/automl-backend automl-backend=automl-backend:${{ github.sha }}
          kubectl set image deployment/automl-frontend automl-frontend=automl-frontend:${{ github.sha }}

  deploy-production:
    needs: deploy-staging
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    environment: production
    steps:
      - name: Deploy to production
        run: |
          # Deploy to production with manual approval
          kubectl set image deployment/automl-backend automl-backend=automl-backend:${{ github.sha }} -n production
          kubectl set image deployment/automl-frontend automl-frontend=automl-frontend:${{ github.sha }} -n production
```

### Deployment Strategy

1. **Development**: Auto-deploy on push to `develop` branch
2. **Staging**: Auto-deploy on merge to `main` branch
3. **Production**: Manual approval required after staging validation
4. **Rollback**: Automated rollback on health check failure

### Health Checks


```python
# Health check endpoints

@app.get("/health")
async def health_check():
    """Basic health check"""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

@app.get("/health/ready")
async def readiness_check(db: Database = Depends(get_db)):
    """Readiness check - verify dependencies"""
    checks = {
        "database": await check_database(db),
        "storage": await check_storage(),
        "redis": await check_redis(),
        "ollama": await check_ollama()
    }
    
    all_healthy = all(checks.values())
    status_code = 200 if all_healthy else 503
    
    return JSONResponse(
        status_code=status_code,
        content={"status": "ready" if all_healthy else "not_ready", "checks": checks}
    )

@app.get("/health/live")
async def liveness_check():
    """Liveness check - verify app is running"""
    return {"status": "alive"}
```

## Frontend Architecture

### Technology Stack

- **React 18**: Component framework
- **TypeScript**: Type safety
- **Vite**: Build tool
- **TanStack Query**: Server state management
- **Zustand**: Client state management
- **React Router**: Navigation
- **Tailwind CSS**: Styling
- **Shadcn/ui**: Component library
- **Recharts**: Data visualization
- **Axios**: HTTP client

### Component Structure


```
frontend/
├── src/
│   ├── components/
│   │   ├── common/
│   │   │   ├── Button.tsx
│   │   │   ├── Input.tsx
│   │   │   ├── Card.tsx
│   │   │   └── Spinner.tsx
│   │   ├── layout/
│   │   │   ├── Header.tsx
│   │   │   ├── Sidebar.tsx
│   │   │   └── Layout.tsx
│   │   ├── workflow/
│   │   │   ├── ProblemStatementForm.tsx
│   │   │   ├── DatasetSelector.tsx
│   │   │   ├── WorkflowProgress.tsx
│   │   │   └── AgentStatus.tsx
│   │   ├── results/
│   │   │   ├── MetricsCard.tsx
│   │   │   ├── ConfusionMatrix.tsx
│   │   │   ├── ROCCurve.tsx
│   │   │   └── ModelCard.tsx
│   │   └── deployment/
│   │       ├── DeploymentForm.tsx
│   │       └── EndpointInfo.tsx
│   ├── pages/
│   │   ├── Home.tsx
│   │   ├── NewRun.tsx
│   │   ├── RunDetails.tsx
│   │   ├── RunHistory.tsx
│   │   └── ModelComparison.tsx
│   ├── hooks/
│   │   ├── useRun.ts
│   │   ├── useDatasets.ts
│   │   └── useWebSocket.ts
│   ├── services/
│   │   ├── api.ts
│   │   └── websocket.ts
│   ├── store/
│   │   └── runStore.ts
│   ├── types/
│   │   └── index.ts
│   └── App.tsx
```

### Key Features

1. **Run Creation Wizard**
   - Step 1: Problem statement input or generation
   - Step 2: Dataset selection (with suggestions)
   - Step 3: Preferences configuration
   - Step 4: Review and submit

2. **Real-time Progress Tracking**
   - WebSocket connection for live updates
   - Agent status indicators
   - Progress bar with current step
   - Log streaming

3. **Results Dashboard**
   - Metrics visualization
   - Interactive plots (confusion matrix, ROC, SHAP)
   - Model card display
   - Artifact download links

4. **Run History**
   - Table with all past runs
   - Filtering and sorting
   - Model comparison view
   - Re-run capability

5. **Deployment Management**
   - Deployment form
   - Endpoint testing interface
   - API documentation viewer

### Example Component


```typescript
// src/pages/NewRun.tsx
import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { createRun } from '../services/api';
import ProblemStatementForm from '../components/workflow/ProblemStatementForm';
import DatasetSelector from '../components/workflow/DatasetSelector';

export default function NewRun() {
  const [step, setStep] = useState(1);
  const [formData, setFormData] = useState({
    problemStatement: '',
    preferences: {}
  });

  const createRunMutation = useMutation({
    mutationFn: createRun,
    onSuccess: (data) => {
      // Navigate to run details page
      navigate(`/runs/${data.run_id}`);
    }
  });

  const handleSubmit = () => {
    createRunMutation.mutate({
      user_id: 'current-user',
      mode: 'ps_provided',
      problem_statement: formData.problemStatement,
      preferences: formData.preferences
    });
  };

  return (
    <div className="max-w-4xl mx-auto p-6">
      <h1 className="text-3xl font-bold mb-6">Create New ML Run</h1>
      
      <div className="mb-8">
        <ProgressSteps current={step} />
      </div>

      {step === 1 && (
        <ProblemStatementForm
          value={formData.problemStatement}
          onChange={(value) => setFormData({ ...formData, problemStatement: value })}
          onNext={() => setStep(2)}
        />
      )}

      {step === 2 && (
        <DatasetSelector
          onBack={() => setStep(1)}
          onNext={() => setStep(3)}
        />
      )}

      {step === 3 && (
        <PreferencesForm
          value={formData.preferences}
          onChange={(value) => setFormData({ ...formData, preferences: value })}
          onBack={() => setStep(2)}
          onSubmit={handleSubmit}
          isLoading={createRunMutation.isPending}
        />
      )}
    </div>
  );
}
```

## Security Considerations

### Authentication & Authorization

- JWT-based authentication
- Role-based access control (RBAC)
- API key management for external services
- Rate limiting per user

### Data Security

- Encryption at rest (S3/MinIO)
- Encryption in transit (TLS)
- PII detection and masking
- Secure credential storage (environment variables, secrets manager)

### API Security

- Input validation with Pydantic
- SQL injection prevention (parameterized queries)
- CORS configuration
- Request size limits

## Monitoring and Observability

### Metrics Collection


```python
# Prometheus metrics

from prometheus_client import Counter, Histogram, Gauge

# Request metrics
http_requests_total = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

http_request_duration = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration',
    ['method', 'endpoint']
)

# Agent metrics
agent_executions_total = Counter(
    'agent_executions_total',
    'Total agent executions',
    ['agent_name', 'status']
)

agent_duration = Histogram(
    'agent_duration_seconds',
    'Agent execution duration',
    ['agent_name']
)

# Run metrics
active_runs = Gauge(
    'active_runs',
    'Number of active runs'
)

completed_runs_total = Counter(
    'completed_runs_total',
    'Total completed runs',
    ['status']
)

# LLM metrics
llm_tokens_total = Counter(
    'llm_tokens_total',
    'Total LLM tokens used',
    ['model', 'type']  # type: prompt or completion
)

llm_latency = Histogram(
    'llm_latency_seconds',
    'LLM inference latency',
    ['model']
)
```

### Logging Strategy

- Structured logging (JSON format)
- Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
- Correlation IDs (run_id) for tracing
- Centralized logging (ELK stack or CloudWatch)

### Alerting Rules


```yaml
# alerting-rules.yml
groups:
  - name: automl_alerts
    interval: 30s
    rules:
      - alert: HighErrorRate
        expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.05
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "High error rate detected"
          
      - alert: AgentFailureRate
        expr: rate(agent_executions_total{status="failed"}[10m]) > 0.1
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "Agent failure rate above threshold"
          
      - alert: LongRunningAgent
        expr: agent_duration_seconds > 600
        labels:
          severity: warning
        annotations:
          summary: "Agent execution taking too long"
          
      - alert: DatabaseConnectionPool
        expr: db_connections_active / db_connections_max > 0.8
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "Database connection pool near capacity"
```

## Configuration Management

### Environment Variables


```bash
# .env.example

# Application
APP_ENV=development
APP_DEBUG=true
LOG_LEVEL=INFO

# API
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4

# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/automl
DATABASE_POOL_SIZE=20

# Redis
REDIS_URL=redis://localhost:6379/0

# Storage
STORAGE_TYPE=minio  # or s3
STORAGE_ENDPOINT=localhost:9000
STORAGE_ACCESS_KEY=minioadmin
STORAGE_SECRET_KEY=minioadmin
STORAGE_BUCKET=automl-artifacts

# LLM (Ollama)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2
OLLAMA_TEMPERATURE=0.7
OLLAMA_MAX_TOKENS=2048

# External APIs
KAGGLE_USERNAME=your_username
KAGGLE_KEY=your_api_key
HUGGINGFACE_TOKEN=your_token

# Security
JWT_SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=60

# Monitoring
PROMETHEUS_PORT=9090
ENABLE_METRICS=true

# CI/CD
DOCKER_REGISTRY=docker.io/yourorg
KUBERNETES_NAMESPACE=automl
```

### Dynamic Configuration (config.yaml)


```yaml
# config/config.yaml

agents:
  problem_statement:
    enabled: true
    timeout_seconds: 60
    retry_attempts: 3
    
  data_collection:
    enabled: true
    timeout_seconds: 300
    sources:
      - name: kaggle
        enabled: true
        max_results: 10
      - name: huggingface
        enabled: true
        max_results: 10
      - name: uci
        enabled: true
        max_results: 10
    synthetic:
      enabled: true
      default_method: sdv_tabular
      
  preprocessing:
    enabled: true
    timeout_seconds: 600
    strategies:
      missing:
        - median
        - mode
        - knn
      encoding:
        - onehot
        - target
        - ordinal
      scaling:
        - standard
        - minmax
        - robust
        
  feature_engineering:
    enabled: true
    timeout_seconds: 600
    max_features: 1000
    
  training:
    enabled: true
    timeout_seconds: 3600
    default_budget_minutes: 20
    algorithms:
      classification:
        - xgboost
        - lightgbm
        - catboost
        - random_forest
        - logistic_regression
      regression:
        - xgboost
        - lightgbm
        - catboost
        - random_forest
        - linear_regression
        
  evaluation:
    enabled: true
    timeout_seconds: 300
    explainability:
      shap: true
      lime: false
      
  deployment:
    enabled: true
    timeout_seconds: 600
    platforms:
      - azure_container_instances
      - azure_kubernetes_service
      - azure_container_apps
      - local

workflow:
  max_concurrent_runs: 10
  checkpoint_interval_seconds: 30
  state_retention_days: 30
  
resources:
  max_dataset_size_gb: 10
  max_memory_gb: 16
  max_cpu_cores: 8
```

## Project Structure


```
agentic-automl-platform/
├── backend/
│   ├── src/
│   │   ├── agents/
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── problem_statement.py
│   │   │   ├── data_collection.py
│   │   │   ├── preprocessing.py
│   │   │   ├── feature_engineering.py
│   │   │   ├── training.py
│   │   │   ├── evaluation.py
│   │   │   └── deployment.py
│   │   ├── orchestrator/
│   │   │   ├── __init__.py
│   │   │   ├── workflow.py
│   │   │   └── state.py
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── main.py
│   │   │   ├── routes/
│   │   │   │   ├── runs.py
│   │   │   │   ├── datasets.py
│   │   │   │   ├── models.py
│   │   │   │   └── deployments.py
│   │   │   └── dependencies.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── database.py
│   │   │   └── schemas.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── storage.py
│   │   │   ├── llm.py
│   │   │   ├── kaggle_client.py
│   │   │   ├── huggingface_client.py
│   │   │   └── uci_client.py
│   │   ├── utils/
│   │   │   ├── __init__.py
│   │   │   ├── logging.py
│   │   │   ├── metrics.py
│   │   │   └── errors.py
│   │   └── config.py
│   ├── tests/
│   │   ├── unit/
│   │   ├── integration/
│   │   └── conftest.py
│   ├── alembic/
│   │   └── versions/
│   ├── requirements.txt
│   ├── Dockerfile
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── hooks/
│   │   ├── services/
│   │   ├── store/
│   │   ├── types/
│   │   └── App.tsx
│   ├── public/
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   └── Dockerfile
├── config/
│   ├── config.yaml
│   └── alerting-rules.yml
├── docker/
│   ├── docker-compose.yml
│   ├── docker-compose.dev.yml
│   └── docker-compose.prod.yml
├── .github/
│   └── workflows/
│       └── ci-cd.yml
├── docs/
│   ├── api.md
│   ├── architecture.md
│   └── deployment.md
├── scripts/
│   ├── setup.sh
│   ├── migrate.sh
│   └── seed_data.py
├── .env.example
├── .gitignore
├── README.md
└── LICENSE
```

## Deployment Architecture

### Docker Compose (Development)


```yaml
# docker-compose.yml
version: '3.8'

services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://automl:automl@postgres:5432/automl
      - REDIS_URL=redis://redis:6379/0
      - STORAGE_ENDPOINT=minio:9000
      - OLLAMA_BASE_URL=http://ollama:11434
    depends_on:
      - postgres
      - redis
      - minio
      - ollama
    volumes:
      - ./backend:/app
    command: uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    ports:
      - "3000:3000"
    environment:
      - VITE_API_URL=http://localhost:8000
    volumes:
      - ./frontend:/app
      - /app/node_modules
    command: npm run dev

  postgres:
    image: postgres:15
    environment:
      - POSTGRES_USER=automl
      - POSTGRES_PASSWORD=automl
      - POSTGRES_DB=automl
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  minio:
    image: minio/minio
    ports:
      - "9000:9000"
      - "9001:9001"
    environment:
      - MINIO_ROOT_USER=minioadmin
      - MINIO_ROOT_PASSWORD=minioadmin
    command: server /data --console-address ":9001"
    volumes:
      - minio_data:/data

  ollama:
    image: ollama/ollama
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    command: serve

  prometheus:
    image: prom/prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./config/prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus

  grafana:
    image: grafana/grafana
    ports:
      - "3001:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes:
      - grafana_data:/var/lib/grafana

volumes:
  postgres_data:
  redis_data:
  minio_data:
  ollama_data:
  prometheus_data:
  grafana_data:
```

### Kubernetes Deployment (Production)


```yaml
# k8s/backend-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: automl-backend
  namespace: automl
spec:
  replicas: 3
  selector:
    matchLabels:
      app: automl-backend
  template:
    metadata:
      labels:
        app: automl-backend
    spec:
      containers:
      - name: backend
        image: automl-backend:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: automl-secrets
              key: database-url
        - name: REDIS_URL
          valueFrom:
            secretKeyRef:
              name: automl-secrets
              key: redis-url
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
        livenessProbe:
          httpGet:
            path: /health/live
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health/ready
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: automl-backend
  namespace: automl
spec:
  selector:
    app: automl-backend
  ports:
  - port: 80
    targetPort: 8000
  type: LoadBalancer
```

## Performance Optimization

### Caching Strategy

1. **Dataset Metadata Cache** (Redis)
   - Cache search results from Kaggle, HF, UCI
   - TTL: 24 hours
   - Invalidate on new dataset upload

2. **LLM Response Cache** (Redis)
   - Cache common problem statement parsings
   - Cache algorithm recommendations
   - TTL: 7 days

3. **Model Predictions Cache** (Redis)
   - Cache predictions for deployed models
   - TTL: 1 hour
   - Invalidate on model update

### Database Optimization

- Indexes on frequently queried columns (run_id, user_id, status)
- Connection pooling (20 connections)
- Query optimization with EXPLAIN ANALYZE
- Partitioning for large tables (runs, artifacts)

### Async Processing

- Use asyncio for I/O-bound operations
- Celery for background tasks (long-running training)
- WebSocket for real-time updates

## Extensibility and Plugin System

### Plugin Interface


```python
# Plugin system for extensibility

from abc import ABC, abstractmethod
from typing import Any, Dict

class DataSourcePlugin(ABC):
    """Base class for data source plugins"""
    
    @abstractmethod
    async def search(self, keywords: List[str], **kwargs) -> List[Dict]:
        """Search for datasets"""
        pass
    
    @abstractmethod
    async def download(self, dataset_id: str, destination: str) -> str:
        """Download dataset"""
        pass
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Plugin name"""
        pass

class AlgorithmPlugin(ABC):
    """Base class for algorithm plugins"""
    
    @abstractmethod
    def train(self, X_train, y_train, **kwargs) -> Any:
        """Train model"""
        pass
    
    @abstractmethod
    def predict(self, model, X_test) -> Any:
        """Make predictions"""
        pass
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Algorithm name"""
        pass
    
    @property
    @abstractmethod
    def supported_tasks(self) -> List[str]:
        """Supported task types"""
        pass

class DeploymentPlugin(ABC):
    """Base class for deployment plugins"""
    
    @abstractmethod
    async def deploy(self, model_uri: str, config: Dict) -> str:
        """Deploy model and return endpoint URL"""
        pass
    
    @abstractmethod
    async def undeploy(self, deployment_id: str) -> bool:
        """Remove deployment"""
        pass
    
    @property
    @abstractmethod
    def platform(self) -> str:
        """Platform name"""
        pass

# Plugin registry
class PluginRegistry:
    def __init__(self):
        self.data_sources: Dict[str, DataSourcePlugin] = {}
        self.algorithms: Dict[str, AlgorithmPlugin] = {}
        self.deployment_platforms: Dict[str, DeploymentPlugin] = {}
    
    def register_data_source(self, plugin: DataSourcePlugin):
        self.data_sources[plugin.name] = plugin
    
    def register_algorithm(self, plugin: AlgorithmPlugin):
        self.algorithms[plugin.name] = plugin
    
    def register_deployment_platform(self, plugin: DeploymentPlugin):
        self.deployment_platforms[plugin.platform] = plugin

# Example custom plugin
class CustomDataSource(DataSourcePlugin):
    @property
    def name(self) -> str:
        return "custom_source"
    
    async def search(self, keywords: List[str], **kwargs) -> List[Dict]:
        # Custom implementation
        pass
    
    async def download(self, dataset_id: str, destination: str) -> str:
        # Custom implementation
        pass
```

## Migration and Rollback

### Database Migrations (Alembic)


```python
# alembic/versions/001_initial_schema.py
"""Initial schema

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSONB

revision = '001'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        'runs',
        sa.Column('run_id', UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', sa.String(255), nullable=False),
        sa.Column('status', sa.String(50), nullable=False),
        sa.Column('problem_statement', sa.Text),
        sa.Column('task_type', sa.String(50)),
        sa.Column('domain', sa.String(100)),
        sa.Column('current_agent', sa.String(100)),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.func.now()),
        sa.Column('updated_at', sa.TIMESTAMP, server_default=sa.func.now()),
        sa.Column('completed_at', sa.TIMESTAMP),
        sa.Column('preferences', JSONB),
        sa.Column('metadata', JSONB)
    )
    
    op.create_index('idx_runs_user_id', 'runs', ['user_id'])
    op.create_index('idx_runs_status', 'runs', ['status'])
    op.create_index('idx_runs_created_at', 'runs', ['created_at'])

def downgrade():
    op.drop_table('runs')
```

### Application Rollback Strategy

1. **Blue-Green Deployment**
   - Maintain two identical production environments
   - Switch traffic between versions
   - Instant rollback by switching back

2. **Canary Deployment**
   - Gradually roll out to subset of users
   - Monitor metrics and errors
   - Automatic rollback on threshold breach

3. **Database Rollback**
   - Alembic downgrade migrations
   - Backup before each migration
   - Point-in-time recovery for PostgreSQL

## Summary

This design provides a comprehensive architecture for the agentic AutoML platform with:

- **7 specialized agents** orchestrated by LangGraph
- **LangChain + Ollama** for local LLM-powered intelligence
- **Mandatory integration** with Kaggle, HuggingFace, and UCI for dataset discovery
- **Dynamic, extensible** plugin system for algorithms and data sources
- **Production-ready** with monitoring, CI/CD, and deployment automation
- **Modern frontend** (React + TypeScript, no Streamlit)
- **Comprehensive testing** and error handling
- **Security and governance** built-in

The system is designed to be fully autonomous while maintaining flexibility for customization and extension.


## Azure Deployment Architecture

### Azure Services Integration

**Core Services:**
- **Azure Container Instances (ACI)**: For model deployment endpoints
- **Azure Kubernetes Service (AKS)**: For production orchestration
- **Azure Container Registry (ACR)**: Docker image storage
- **Azure PostgreSQL Flexible Server**: Managed database
- **Azure Redis Cache**: Caching and message queue
- **Azure Blob Storage**: Artifact and dataset storage
- **Azure Key Vault**: Secrets management
- **Azure Monitor**: Logging and metrics
- **Azure Application Insights**: APM and tracing

### Azure Deployment Configuration

```python
# Azure-specific deployment implementation

from azure.identity import DefaultAzureCredential
from azure.mgmt.containerinstance import ContainerInstanceManagementClient
from azure.mgmt.containerinstance.models import (
    ContainerGroup, Container, ContainerPort, Port,
    ResourceRequirements, ResourceRequests, OperatingSystemTypes,
    ImageRegistryCredential
)

class AzureDeploymentPlugin(DeploymentPlugin):
    def __init__(self):
        self.credential = DefaultAzureCredential()
        self.subscription_id = os.getenv("AZURE_SUBSCRIPTION_ID")
        self.resource_group = os.getenv("AZURE_RESOURCE_GROUP")
        self.aci_client = ContainerInstanceManagementClient(
            self.credential, self.subscription_id
        )
    
    @property
    def platform(self) -> str:
        return "azure_container_instances"
    
    async def deploy(self, model_uri: str, config: Dict) -> str:
        """Deploy model to Azure Container Instances"""
        
        container_group_name = f"model-{config['run_id'][:8]}"
        container_image = f"{config['acr_name']}.azurecr.io/model:{config['run_id']}"
        
        # Define container
        container = Container(
            name=container_group_name,
            image=container_image,
            resources=ResourceRequirements(
                requests=ResourceRequests(
                    memory_in_gb=config.get('memory_gb', 2),
                    cpu=config.get('cpu', 1)
                )
            ),
            ports=[ContainerPort(port=8000)],
            environment_variables=[
                {"name": "MODEL_URI", "value": model_uri},
                {"name": "RUN_ID", "value": config['run_id']}
            ]
        )
        
        # Define container group
        container_group = ContainerGroup(
            location=config.get('location', 'eastus'),
            containers=[container],
            os_type=OperatingSystemTypes.linux,
            ip_address={
                "ports": [Port(protocol="TCP", port=8000)],
                "type": "Public",
                "dns_name_label": container_group_name
            },
            image_registry_credentials=[
                ImageRegistryCredential(
                    server=f"{config['acr_name']}.azurecr.io",
                    username=config['acr_username'],
                    password=config['acr_password']
                )
            ]
        )
        
        # Create container instance
        result = self.aci_client.container_groups.begin_create_or_update(
            self.resource_group,
            container_group_name,
            container_group
        ).result()
        
        # Return endpoint URL
        fqdn = result.ip_address.fqdn
        endpoint_url = f"http://{fqdn}:8000"
        
        return endpoint_url
    
    async def undeploy(self, deployment_id: str) -> bool:
        """Remove Azure Container Instance"""
        try:
            self.aci_client.container_groups.begin_delete(
                self.resource_group,
                deployment_id
            ).result()
            return True
        except Exception as e:
            logger.error(f"Failed to undeploy: {e}")
            return False
```

### Azure Environment Variables

```bash
# .env.azure

# Azure Core
AZURE_SUBSCRIPTION_ID=your-subscription-id
AZURE_TENANT_ID=your-tenant-id
AZURE_CLIENT_ID=your-client-id
AZURE_CLIENT_SECRET=your-client-secret
AZURE_RESOURCE_GROUP=automl-rg
AZURE_LOCATION=eastus

# Azure Container Registry
AZURE_ACR_NAME=automlacr
AZURE_ACR_USERNAME=automlacr
AZURE_ACR_PASSWORD=your-acr-password

# Azure PostgreSQL
AZURE_POSTGRES_HOST=automl-postgres.postgres.database.azure.com
AZURE_POSTGRES_USER=automl_admin
AZURE_POSTGRES_PASSWORD=your-postgres-password
AZURE_POSTGRES_DATABASE=automl
AZURE_POSTGRES_SSL_MODE=require

# Azure Redis Cache
AZURE_REDIS_HOST=automl-redis.redis.cache.windows.net
AZURE_REDIS_PORT=6380
AZURE_REDIS_PASSWORD=your-redis-password
AZURE_REDIS_SSL=true

# Azure Blob Storage
AZURE_STORAGE_ACCOUNT=automlartstorage
AZURE_STORAGE_KEY=your-storage-key
AZURE_STORAGE_CONTAINER=artifacts

# Azure Key Vault
AZURE_KEY_VAULT_NAME=automl-keyvault

# Azure Monitor
AZURE_APP_INSIGHTS_KEY=your-instrumentation-key
```

### Azure Infrastructure as Code (Terraform)

```hcl
# terraform/main.tf

terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0"
    }
  }
}

provider "azurerm" {
  features {}
}

# Resource Group
resource "azurerm_resource_group" "automl" {
  name     = "automl-rg"
  location = "East US"
}

# Azure Container Registry
resource "azurerm_container_registry" "automl" {
  name                = "automlacr"
  resource_group_name = azurerm_resource_group.automl.name
  location            = azurerm_resource_group.automl.location
  sku                 = "Standard"
  admin_enabled       = true
}

# Azure PostgreSQL Flexible Server
resource "azurerm_postgresql_flexible_server" "automl" {
  name                   = "automl-postgres"
  resource_group_name    = azurerm_resource_group.automl.name
  location               = azurerm_resource_group.automl.location
  version                = "15"
  administrator_login    = "automl_admin"
  administrator_password = var.postgres_password
  storage_mb             = 32768
  sku_name               = "GP_Standard_D2s_v3"
}

# Azure Redis Cache
resource "azurerm_redis_cache" "automl" {
  name                = "automl-redis"
  location            = azurerm_resource_group.automl.location
  resource_group_name = azurerm_resource_group.automl.name
  capacity            = 1
  family              = "C"
  sku_name            = "Standard"
  enable_non_ssl_port = false
  minimum_tls_version = "1.2"
}

# Azure Storage Account
resource "azurerm_storage_account" "automl" {
  name                     = "automlartstorage"
  resource_group_name      = azurerm_resource_group.automl.name
  location                 = azurerm_resource_group.automl.location
  account_tier             = "Standard"
  account_replication_type = "LRS"
}

resource "azurerm_storage_container" "artifacts" {
  name                  = "artifacts"
  storage_account_name  = azurerm_storage_account.automl.name
  container_access_type = "private"
}

# Azure Key Vault
resource "azurerm_key_vault" "automl" {
  name                = "automl-keyvault"
  location            = azurerm_resource_group.automl.location
  resource_group_name = azurerm_resource_group.automl.name
  tenant_id           = data.azurerm_client_config.current.tenant_id
  sku_name            = "standard"
}

# Azure Kubernetes Service (for production)
resource "azurerm_kubernetes_cluster" "automl" {
  name                = "automl-aks"
  location            = azurerm_resource_group.automl.location
  resource_group_name = azurerm_resource_group.automl.name
  dns_prefix          = "automl"

  default_node_pool {
    name       = "default"
    node_count = 3
    vm_size    = "Standard_D4s_v3"
  }

  identity {
    type = "SystemAssigned"
  }
}

# Azure Application Insights
resource "azurerm_application_insights" "automl" {
  name                = "automl-insights"
  location            = azurerm_resource_group.automl.location
  resource_group_name = azurerm_resource_group.automl.name
  application_type    = "web"
}
```

### Azure CI/CD Pipeline (Azure DevOps)

```yaml
# azure-pipelines.yml

trigger:
  branches:
    include:
      - main
      - develop

pool:
  vmImage: 'ubuntu-latest'

variables:
  - group: automl-variables
  - name: acrName
    value: 'automlacr'
  - name: imageRepository
    value: 'automl-backend'
  - name: dockerfilePath
    value: 'backend/Dockerfile'

stages:
  - stage: Build
    jobs:
      - job: Lint
        steps:
          - task: UsePythonVersion@0
            inputs:
              versionSpec: '3.10'
          - script: |
              pip install black ruff mypy
              black --check .
              ruff check .
              mypy src/
            displayName: 'Run linters'

      - job: Test
        steps:
          - task: UsePythonVersion@0
            inputs:
              versionSpec: '3.10'
          - script: |
              pip install -r requirements.txt
              pip install pytest pytest-cov pytest-asyncio
              pytest tests/ --cov=src --cov-report=xml
            displayName: 'Run tests'
          - task: PublishCodeCoverageResults@1
            inputs:
              codeCoverageTool: 'Cobertura'
              summaryFileLocation: 'coverage.xml'

      - job: BuildImage
        dependsOn: [Lint, Test]
        steps:
          - task: Docker@2
            displayName: 'Build and push image'
            inputs:
              command: buildAndPush
              repository: $(imageRepository)
              dockerfile: $(dockerfilePath)
              containerRegistry: $(acrName)
              tags: |
                $(Build.BuildId)
                latest

  - stage: DeployStaging
    dependsOn: Build
    condition: and(succeeded(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))
    jobs:
      - deployment: DeployToStaging
        environment: 'staging'
        strategy:
          runOnce:
            deploy:
              steps:
                - task: AzureCLI@2
                  inputs:
                    azureSubscription: 'Azure-Subscription'
                    scriptType: 'bash'
                    scriptLocation: 'inlineScript'
                    inlineScript: |
                      az container create \
                        --resource-group automl-rg \
                        --name automl-backend-staging \
                        --image $(acrName).azurecr.io/$(imageRepository):$(Build.BuildId) \
                        --cpu 2 --memory 4 \
                        --registry-login-server $(acrName).azurecr.io \
                        --registry-username $(acrUsername) \
                        --registry-password $(acrPassword) \
                        --dns-name-label automl-staging \
                        --ports 8000

  - stage: DeployProduction
    dependsOn: DeployStaging
    condition: and(succeeded(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))
    jobs:
      - deployment: DeployToProduction
        environment: 'production'
        strategy:
          runOnce:
            deploy:
              steps:
                - task: Kubernetes@1
                  inputs:
                    connectionType: 'Azure Resource Manager'
                    azureSubscriptionEndpoint: 'Azure-Subscription'
                    azureResourceGroup: 'automl-rg'
                    kubernetesCluster: 'automl-aks'
                    command: 'set'
                    arguments: 'image deployment/automl-backend automl-backend=$(acrName).azurecr.io/$(imageRepository):$(Build.BuildId)'
```

### Azure Storage Integration

```python
# services/azure_storage.py

from azure.storage.blob import BlobServiceClient, BlobClient
from azure.identity import DefaultAzureCredential

class AzureStorageService:
    def __init__(self):
        account_url = f"https://{os.getenv('AZURE_STORAGE_ACCOUNT')}.blob.core.windows.net"
        self.credential = DefaultAzureCredential()
        self.blob_service_client = BlobServiceClient(
            account_url=account_url,
            credential=self.credential
        )
        self.container_name = os.getenv('AZURE_STORAGE_CONTAINER', 'artifacts')
    
    async def save_dataframe(self, df: pd.DataFrame, run_id: str, filename: str) -> str:
        """Save DataFrame to Azure Blob Storage"""
        blob_name = f"{run_id}/{filename}"
        blob_client = self.blob_service_client.get_blob_client(
            container=self.container_name,
            blob=blob_name
        )
        
        # Convert to parquet bytes
        buffer = io.BytesIO()
        df.to_parquet(buffer, index=False)
        buffer.seek(0)
        
        # Upload
        blob_client.upload_blob(buffer, overwrite=True)
        
        return f"azure://{self.container_name}/{blob_name}"
    
    async def load_dataframe(self, uri: str) -> pd.DataFrame:
        """Load DataFrame from Azure Blob Storage"""
        # Parse URI: azure://container/run_id/filename
        parts = uri.replace("azure://", "").split("/")
        container = parts[0]
        blob_name = "/".join(parts[1:])
        
        blob_client = self.blob_service_client.get_blob_client(
            container=container,
            blob=blob_name
        )
        
        # Download and read
        stream = io.BytesIO()
        blob_client.download_blob().readinto(stream)
        stream.seek(0)
        
        return pd.read_parquet(stream)
```

This Azure-specific design ensures the platform is fully integrated with Azure services for production deployment.
