"""Prompt templates for LLM-powered agents."""

from typing import Any, Dict, List


class PromptTemplates:
    """Collection of prompt templates for different agents."""

    @staticmethod
    def problem_statement_parse(problem_statement: str) -> str:
        """
        Prompt for parsing problem statement.

        Args:
            problem_statement: User's problem statement

        Returns:
            str: Formatted prompt
        """
        return f"""You are an expert ML consultant. Analyze the following problem statement and extract structured information.

Problem Statement:
{problem_statement}

Extract and return the following information as JSON:
{{
    "task_type": "classification | regression | time-series | nlp | computer_vision",
    "domain": "finance | healthcare | e-commerce | etc.",
    "target": "name of target variable",
    "entities": ["list", "of", "key", "entities"],
    "keywords": ["list", "of", "relevant", "keywords"],
    "constraints": {{
        "latency_ms_budget": number or null,
        "training_budget_minutes": number or null
    }},
    "plan": {{
        "required_modalities": ["tabular | text | image"],
        "candidate_sources": ["kaggle", "huggingface", "uci"],
        "candidate_models": ["model1", "model2", "model3"],
        "metrics": ["metric1", "metric2"]
    }}
}}

Return ONLY the JSON object, no additional text."""

    @staticmethod
    def problem_statement_generate(domain: str, goal: str) -> str:
        """
        Prompt for generating problem statement options.

        Args:
            domain: Problem domain
            goal: User's goal

        Returns:
            str: Formatted prompt
        """
        return f"""You are an expert ML consultant. Generate 3 different problem statement options for the following:

Domain: {domain}
Goal: {goal}

For each option, provide:
- A clear title
- A detailed problem statement
- Task type (classification, regression, etc.)
- Recommended evaluation metrics

Return as JSON:
{{
    "options": [
        {{
            "title": "Option Title",
            "statement": "Detailed problem statement...",
            "task_type": "classification",
            "metrics": ["f1", "roc_auc"]
        }}
    ]
}}

Return ONLY the JSON object, no additional text."""

    @staticmethod
    def dataset_ranking(candidates: List[Dict[str, Any]], problem_context: Dict[str, Any]) -> str:
        """
        Prompt for ranking dataset candidates.

        Args:
            candidates: List of dataset candidates
            problem_context: Problem context information

        Returns:
            str: Formatted prompt
        """
        import json
        
        return f"""You are an expert data scientist. Rank these datasets for the given ML task.

Problem Context:
{json.dumps(problem_context, indent=2)}

Dataset Candidates:
{json.dumps(candidates, indent=2)}

Rank the datasets based on:
1. Schema compatibility with problem requirements
2. Dataset size and quality
3. License compatibility
4. Data recency and relevance

Return top 5 datasets as JSON:
{{
    "ranked_datasets": [
        {{
            "name": "dataset_name",
            "source": "kaggle | huggingface | uci",
            "score": 0.95,
            "reasoning": "Why this dataset is suitable..."
        }}
    ]
}}

Return ONLY the JSON object, no additional text."""

    @staticmethod
    def preprocessing_strategy(data_profile: Dict[str, Any], task_type: str) -> str:
        """
        Prompt for recommending preprocessing strategy.

        Args:
            data_profile: Data profiling information
            task_type: ML task type

        Returns:
            str: Formatted prompt
        """
        import json
        
        return f"""You are an expert data scientist. Recommend preprocessing strategies for this dataset.

Data Profile:
{json.dumps(data_profile, indent=2)}

Task Type: {task_type}

Recommend strategies for:
1. Missing value handling (median, mode, knn, drop)
2. Categorical encoding (onehot, target, ordinal)
3. Feature scaling (standard, minmax, robust, none)
4. Imbalance handling (smote, adasyn, undersample, none)
5. Train/test split method (stratified, random, time-based)

Return as JSON:
{{
    "missing": "median",
    "encoding": "target",
    "scaling": "standard",
    "imbalance": "smote",
    "split": {{
        "method": "stratified",
        "test_size": 0.2,
        "cv_folds": 5
    }}
}}

Return ONLY the JSON object, no additional text."""

    @staticmethod
    def feature_engineering_suggestions(
        data_info: Dict[str, Any], task_type: str
    ) -> str:
        """
        Prompt for suggesting feature engineering strategies.

        Args:
            data_info: Information about the dataset
            task_type: ML task type

        Returns:
            str: Formatted prompt
        """
        import json
        
        return f"""You are an expert feature engineer. Suggest feature engineering strategies for this dataset.

Dataset Information:
{json.dumps(data_info, indent=2)}

Task Type: {task_type}

Suggest which feature engineering techniques to apply:
- polynomial: Create polynomial features (degree 2-3)
- interactions: Create interaction terms between important features
- temporal: Extract temporal features from datetime columns
- aggregations: Create aggregation features by groups
- text_embeddings: Create text embeddings (if text columns exist)
- image_features: Extract image features (if image data exists)

Return as JSON:
{{
    "strategies": ["polynomial", "interactions", "temporal"],
    "reasoning": "Explanation of why these strategies are suitable..."
}}

Return ONLY the JSON object, no additional text."""

    @staticmethod
    def algorithm_selection(
        task_type: str,
        domain: str,
        dataset_size: int,
        n_features: int,
        budget_minutes: int,
    ) -> str:
        """
        Prompt for selecting ML algorithms.

        Args:
            task_type: ML task type
            domain: Problem domain
            dataset_size: Number of rows in dataset
            n_features: Number of features
            budget_minutes: Training time budget

        Returns:
            str: Formatted prompt
        """
        return f"""You are an expert ML engineer. Select the best algorithms for this ML task.

Task Details:
- Task Type: {task_type}
- Domain: {domain}
- Dataset Size: {dataset_size} rows
- Number of Features: {n_features}
- Training Budget: {budget_minutes} minutes

Available Algorithms:
For Classification: XGBoost, LightGBM, CatBoost, RandomForest, LogisticRegression, NeuralNetwork, SVM
For Regression: XGBoost, LightGBM, CatBoost, RandomForest, LinearRegression, NeuralNetwork, SVR

Select top 5 algorithms considering:
1. Task type suitability
2. Dataset size (avoid deep learning for small datasets)
3. Domain characteristics (e.g., tree models for tabular data)
4. Training time budget

Return as JSON (list of algorithm names):
{{
    "algorithms": ["XGBoost", "LightGBM", "CatBoost", "RandomForest", "LogisticRegression"]
}}

Return ONLY the JSON object, no additional text."""

    @staticmethod
    def model_card_generation(
        problem_statement: str,
        task_type: str,
        domain: str,
        best_model: str,
        metrics: Dict[str, float],
        training_details: Dict[str, Any],
    ) -> str:
        """
        Prompt for generating model card.

        Args:
            problem_statement: Original problem statement
            task_type: ML task type
            domain: Problem domain
            best_model: Name of best performing model
            metrics: Evaluation metrics
            training_details: Training configuration details

        Returns:
            str: Formatted prompt
        """
        import json
        
        return f"""You are an expert ML engineer. Generate a comprehensive model card for this trained model.

Problem Statement:
{problem_statement}

Model Details:
- Task Type: {task_type}
- Domain: {domain}
- Best Model: {best_model}

Performance Metrics:
{json.dumps(metrics, indent=2)}

Training Details:
{json.dumps(training_details, indent=2)}

Generate a model card in Markdown format with the following sections:

# Model Card: [Model Name]

## Model Overview
[Brief description of the model and its purpose]

## Intended Use
[Who should use this model and for what purpose]

## Performance Metrics
[Detailed breakdown of performance metrics with interpretation]

## Training Details
[Information about training data, algorithms, hyperparameters]

## Limitations and Biases
[Known limitations, potential biases, and failure modes]

## Ethical Considerations
[Ethical implications and responsible use guidelines]

## Recommendations
[Recommendations for deployment and monitoring]

Return the complete model card in Markdown format."""

    @staticmethod
    def evaluation_interpretation(
        metrics: Dict[str, float], task_type: str, domain: str, business_context: str
    ) -> str:
        """
        Prompt for interpreting evaluation results.

        Args:
            metrics: Evaluation metrics
            task_type: ML task type
            domain: Problem domain
            business_context: Business context and requirements

        Returns:
            str: Formatted prompt
        """
        import json
        
        return f"""You are an expert ML consultant. Interpret these evaluation results in business context.

Metrics:
{json.dumps(metrics, indent=2)}

Task Type: {task_type}
Domain: {domain}
Business Context: {business_context}

Provide:
1. Interpretation of each metric
2. Overall model quality assessment
3. Business impact analysis
4. Recommendations for improvement
5. Deployment readiness assessment

Return as JSON:
{{
    "interpretation": "Overall interpretation...",
    "quality_assessment": "excellent | good | acceptable | poor",
    "business_impact": "Expected business impact...",
    "recommendations": ["recommendation1", "recommendation2"],
    "deployment_ready": true/false,
    "reasoning": "Detailed reasoning..."
}}

Return ONLY the JSON object, no additional text."""

    @staticmethod
    def deployment_code_generation(
        model_name: str,
        task_type: str,
        feature_names: List[str],
        target_name: str,
    ) -> str:
        """
        Prompt for generating deployment code.

        Args:
            model_name: Name of the model
            task_type: ML task type
            feature_names: List of feature names
            target_name: Name of target variable

        Returns:
            str: Formatted prompt
        """
        return f"""You are an expert Python developer. Generate FastAPI code for serving this ML model.

Model Details:
- Model Name: {model_name}
- Task Type: {task_type}
- Features: {', '.join(feature_names[:10])}{'...' if len(feature_names) > 10 else ''}
- Target: {target_name}

Generate complete FastAPI application code with:
1. Pydantic models for request/response validation
2. /predict endpoint that accepts features and returns predictions
3. /health endpoint for health checks
4. Proper error handling
5. Input validation
6. Logging

The code should:
- Load the model from 'model.pkl'
- Load the transformer from 'transformer.joblib'
- Handle preprocessing
- Return predictions with confidence scores (for classification)

Return ONLY the Python code, no explanations."""


# Global instance
prompts = PromptTemplates()
