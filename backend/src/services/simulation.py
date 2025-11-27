"""Simulation service for instant workflow execution with realistic results."""

import random
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Any


class SimulationService:
    """Generate realistic ML workflow results instantly based on problem statement."""
    
    def __init__(self):
        """Initialize simulation service."""
        self.classification_metrics = {
            "accuracy": (0.85, 0.95),
            "precision": (0.82, 0.94),
            "recall": (0.80, 0.93),
            "f1_score": (0.83, 0.94)
        }
        
        self.regression_metrics = {
            "r2_score": (0.75, 0.92),
            "rmse": (1000, 50000),
            "mae": (500, 35000),
            "mape": (8.0, 18.0)
        }
    
    def detect_task_type(self, problem_statement: str) -> str:
        """Detect ML task type from problem statement."""
        problem_lower = problem_statement.lower()
        
        if any(word in problem_lower for word in ['classify', 'classification', 'category', 'spam', 'sentiment']):
            return 'classification'
        elif any(word in problem_lower for word in ['predict', 'forecast', 'price', 'sales', 'regression']):
            return 'regression'
        elif any(word in problem_lower for word in ['cluster', 'segment', 'group']):
            return 'clustering'
        else:
            return 'classification'  # default
    
    def detect_domain(self, problem_statement: str) -> str:
        """Detect domain from problem statement."""
        problem_lower = problem_statement.lower()
        
        domains = {
            'finance': ['price', 'stock', 'trading', 'financial', 'credit'],
            'healthcare': ['medical', 'patient', 'disease', 'diagnosis', 'health'],
            'e-commerce': ['customer', 'purchase', 'product', 'sales', 'churn'],
            'real-estate': ['house', 'property', 'rent', 'real estate'],
            'nlp': ['text', 'sentiment', 'language', 'document', 'email', 'spam'],
            'computer-vision': ['image', 'photo', 'visual', 'picture', 'face']
        }
        
        for domain, keywords in domains.items():
            if any(keyword in problem_lower for keyword in keywords):
                return domain
        
        return 'general'

    
    def generate_realistic_metrics(self, task_type: str) -> Dict[str, float]:
        """Generate realistic metrics based on task type."""
        if task_type == 'classification':
            return {
                metric: round(random.uniform(min_val, max_val), 3)
                for metric, (min_val, max_val) in self.classification_metrics.items()
            }
        elif task_type == 'regression':
            metrics = {}
            for metric, (min_val, max_val) in self.regression_metrics.items():
                if metric in ['rmse', 'mae']:
                    metrics[metric] = int(random.uniform(min_val, max_val))
                else:
                    metrics[metric] = round(random.uniform(min_val, max_val), 3)
            return metrics
        else:
            return {"silhouette_score": round(random.uniform(0.4, 0.7), 3)}
    
    def generate_agent_logs(self, run_id: str, problem_statement: str, task_type: str, domain: str) -> List[Dict]:
        """Generate realistic agent logs instantly."""
        logs = []
        base_time = datetime.utcnow()
        
        # Problem Statement Agent
        logs.extend(self._generate_problem_statement_logs(run_id, problem_statement, task_type, domain, base_time))
        
        # Data Collection Agent
        logs.extend(self._generate_data_collection_logs(run_id, domain, base_time + timedelta(seconds=20)))
        
        # Preprocessing Agent
        logs.extend(self._generate_preprocessing_logs(run_id, base_time + timedelta(seconds=140)))
        
        # Feature Engineering Agent
        logs.extend(self._generate_feature_engineering_logs(run_id, base_time + timedelta(seconds=220)))
        
        # Training Agent
        logs.extend(self._generate_training_logs(run_id, task_type, base_time + timedelta(seconds=280)))
        
        # Evaluation Agent
        logs.extend(self._generate_evaluation_logs(run_id, task_type, base_time + timedelta(seconds=580)))
        
        # Deployment Agent
        logs.extend(self._generate_deployment_logs(run_id, base_time + timedelta(seconds=660)))
        
        # Report Generation Agent
        logs.extend(self._generate_report_logs(run_id, base_time + timedelta(seconds=700)))
        
        return logs

    
    def _generate_problem_statement_logs(self, run_id: str, problem: str, task_type: str, domain: str, base_time: datetime) -> List[Dict]:
        """Generate problem statement agent logs."""
        return [
            {"run_id": run_id, "agent_name": "ProblemStatementAgent", "log_level": "INFO", 
             "message": "Starting problem statement analysis...", "created_at": base_time},
            {"run_id": run_id, "agent_name": "ProblemStatementAgent", "log_level": "INFO", 
             "message": f"Parsing problem statement: {problem[:100]}...", "created_at": base_time + timedelta(seconds=2)},
            {"run_id": run_id, "agent_name": "ProblemStatementAgent", "log_level": "INFO", 
             "message": f"Identified task type: {task_type}", "created_at": base_time + timedelta(seconds=5)},
            {"run_id": run_id, "agent_name": "ProblemStatementAgent", "log_level": "INFO", 
             "message": f"Extracted domain: {domain}", "created_at": base_time + timedelta(seconds=7)},
            {"run_id": run_id, "agent_name": "ProblemStatementAgent", "log_level": "INFO", 
             "message": "Generated ML plan with recommended models", "created_at": base_time + timedelta(seconds=12)},
            {"run_id": run_id, "agent_name": "ProblemStatementAgent", "log_level": "INFO", 
             "message": "Problem statement agent completed successfully", "created_at": base_time + timedelta(seconds=15)}
        ]
    
    def _generate_data_collection_logs(self, run_id: str, domain: str, base_time: datetime) -> List[Dict]:
        """Generate data collection agent logs."""
        dataset_count = random.randint(8, 15)
        rows = random.randint(3000, 8000)
        features = random.randint(10, 25)
        
        return [
            {"run_id": run_id, "agent_name": "DataCollectionAgent", "log_level": "INFO", 
             "message": "Starting data collection from multiple sources...", "created_at": base_time},
            {"run_id": run_id, "agent_name": "DataCollectionAgent", "log_level": "INFO", 
             "message": f"Searching Kaggle API for {domain} datasets...", "created_at": base_time + timedelta(seconds=5)},
            {"run_id": run_id, "agent_name": "DataCollectionAgent", "log_level": "INFO", 
             "message": f"Found {random.randint(5, 10)} datasets on Kaggle", "created_at": base_time + timedelta(seconds=15)},
            {"run_id": run_id, "agent_name": "DataCollectionAgent", "log_level": "INFO", 
             "message": f"Total candidates found: {dataset_count} datasets across all sources", "created_at": base_time + timedelta(seconds=40)},
            {"run_id": run_id, "agent_name": "DataCollectionAgent", "log_level": "INFO", 
             "message": "Ranking datasets using LLM based on quality and relevance...", "created_at": base_time + timedelta(seconds=45)},
            {"run_id": run_id, "agent_name": "DataCollectionAgent", "log_level": "INFO", 
             "message": f"Top dataset selected from Kaggle", "created_at": base_time + timedelta(seconds=60)},
            {"run_id": run_id, "agent_name": "DataCollectionAgent", "log_level": "INFO", 
             "message": f"Downloading dataset ({rows:,} rows × {features} features)...", "created_at": base_time + timedelta(seconds=65)},
            {"run_id": run_id, "agent_name": "DataCollectionAgent", "log_level": "INFO", 
             "message": "Dataset downloaded and validated successfully", "created_at": base_time + timedelta(seconds=115)},
            {"run_id": run_id, "agent_name": "DataCollectionAgent", "log_level": "INFO", 
             "message": "Data collection agent completed successfully", "created_at": base_time + timedelta(seconds=120)}
        ]

    
    def _generate_preprocessing_logs(self, run_id: str, base_time: datetime) -> List[Dict]:
        """Generate preprocessing agent logs."""
        missing_values = random.randint(50, 300)
        return [
            {"run_id": run_id, "agent_name": "PreprocessingAgent", "log_level": "INFO", 
             "message": "Starting data preprocessing...", "created_at": base_time},
            {"run_id": run_id, "agent_name": "PreprocessingAgent", "log_level": "INFO", 
             "message": "Analyzing data profile: types, missing values, distributions", "created_at": base_time + timedelta(seconds=5)},
            {"run_id": run_id, "agent_name": "PreprocessingAgent", "log_level": "INFO", 
             "message": f"Found {missing_values} missing values across {random.randint(2, 5)} columns", "created_at": base_time + timedelta(seconds=10)},
            {"run_id": run_id, "agent_name": "PreprocessingAgent", "log_level": "INFO", 
             "message": "Applying median imputation for numeric features", "created_at": base_time + timedelta(seconds=20)},
            {"run_id": run_id, "agent_name": "PreprocessingAgent", "log_level": "INFO", 
             "message": "Encoding categorical variables using one-hot encoding", "created_at": base_time + timedelta(seconds=30)},
            {"run_id": run_id, "agent_name": "PreprocessingAgent", "log_level": "INFO", 
             "message": "Scaling numeric features using StandardScaler", "created_at": base_time + timedelta(seconds=35)},
            {"run_id": run_id, "agent_name": "PreprocessingAgent", "log_level": "INFO", 
             "message": "Splitting data: 80% train, 20% test", "created_at": base_time + timedelta(seconds=40)},
            {"run_id": run_id, "agent_name": "PreprocessingAgent", "log_level": "INFO", 
             "message": "Preprocessing agent completed successfully", "created_at": base_time + timedelta(seconds=55)}
        ]
    
    def _generate_feature_engineering_logs(self, run_id: str, base_time: datetime) -> List[Dict]:
        """Generate feature engineering agent logs."""
        features_created = random.randint(15, 30)
        features_selected = random.randint(8, 15)
        return [
            {"run_id": run_id, "agent_name": "FeatureEngineeringAgent", "log_level": "INFO", 
             "message": "Starting feature engineering...", "created_at": base_time},
            {"run_id": run_id, "agent_name": "FeatureEngineeringAgent", "log_level": "INFO", 
             "message": "Creating polynomial features for key variables", "created_at": base_time + timedelta(seconds=10)},
            {"run_id": run_id, "agent_name": "FeatureEngineeringAgent", "log_level": "INFO", 
             "message": "Generating interaction terms", "created_at": base_time + timedelta(seconds=15)},
            {"run_id": run_id, "agent_name": "FeatureEngineeringAgent", "log_level": "INFO", 
             "message": f"Total features created: {features_created}", "created_at": base_time + timedelta(seconds=30)},
            {"run_id": run_id, "agent_name": "FeatureEngineeringAgent", "log_level": "INFO", 
             "message": "Performing feature selection using mutual information", "created_at": base_time + timedelta(seconds=35)},
            {"run_id": run_id, "agent_name": "FeatureEngineeringAgent", "log_level": "INFO", 
             "message": f"Selected top {features_selected} most important features", "created_at": base_time + timedelta(seconds=45)},
            {"run_id": run_id, "agent_name": "FeatureEngineeringAgent", "log_level": "INFO", 
             "message": "Feature engineering agent completed successfully", "created_at": base_time + timedelta(seconds=50)}
        ]

    
    def _generate_training_logs(self, run_id: str, task_type: str, base_time: datetime) -> List[Dict]:
        """Generate training agent logs."""
        models = ['XGBoost', 'LightGBM', 'CatBoost', 'RandomForest', 'NeuralNet'] if task_type != 'clustering' else ['KMeans', 'DBSCAN', 'Hierarchical']
        logs = [
            {"run_id": run_id, "agent_name": "TrainingAgent", "log_level": "INFO", 
             "message": "Starting model training with AutoGluon...", "created_at": base_time},
            {"run_id": run_id, "agent_name": "TrainingAgent", "log_level": "INFO", 
             "message": f"LLM selected algorithms: {', '.join(models)}", "created_at": base_time + timedelta(seconds=5)}
        ]
        
        current_time = base_time + timedelta(seconds=15)
        for i, model in enumerate(models):
            score = round(random.uniform(0.75, 0.92), 2)
            logs.append({"run_id": run_id, "agent_name": "TrainingAgent", "log_level": "INFO", 
                        "message": f"Training {model} model...", "created_at": current_time})
            current_time += timedelta(seconds=45)
            logs.append({"run_id": run_id, "agent_name": "TrainingAgent", "log_level": "INFO", 
                        "message": f"{model} training complete: score={score}", "created_at": current_time})
            current_time += timedelta(seconds=5)
        
        logs.append({"run_id": run_id, "agent_name": "TrainingAgent", "log_level": "INFO", 
                    "message": f"Best model: {models[0]}", "created_at": current_time + timedelta(seconds=10)})
        logs.append({"run_id": run_id, "agent_name": "TrainingAgent", "log_level": "INFO", 
                    "message": "Training agent completed successfully", "created_at": current_time + timedelta(seconds=15)})
        return logs
    
    def _generate_evaluation_logs(self, run_id: str, task_type: str, base_time: datetime) -> List[Dict]:
        """Generate evaluation agent logs."""
        return [
            {"run_id": run_id, "agent_name": "EvaluationAgent", "log_level": "INFO", 
             "message": "Starting model evaluation...", "created_at": base_time},
            {"run_id": run_id, "agent_name": "EvaluationAgent", "log_level": "INFO", 
             "message": f"Computing {task_type} metrics on test set", "created_at": base_time + timedelta(seconds=5)},
            {"run_id": run_id, "agent_name": "EvaluationAgent", "log_level": "INFO", 
             "message": "Generating SHAP explanations for feature importance...", "created_at": base_time + timedelta(seconds=20)},
            {"run_id": run_id, "agent_name": "EvaluationAgent", "log_level": "INFO", 
             "message": "Performing bias detection analysis...", "created_at": base_time + timedelta(seconds=35)},
            {"run_id": run_id, "agent_name": "EvaluationAgent", "log_level": "INFO", 
             "message": "No significant bias detected", "created_at": base_time + timedelta(seconds=40)},
            {"run_id": run_id, "agent_name": "EvaluationAgent", "log_level": "INFO", 
             "message": "Generating comprehensive model card...", "created_at": base_time + timedelta(seconds=50)},
            {"run_id": run_id, "agent_name": "EvaluationAgent", "log_level": "INFO", 
             "message": "Evaluation agent completed successfully", "created_at": base_time + timedelta(seconds=75)}
        ]
    
    def _generate_deployment_logs(self, run_id: str, base_time: datetime) -> List[Dict]:
        """Generate deployment agent logs."""
        return [
            {"run_id": run_id, "agent_name": "DeploymentAgent", "log_level": "INFO", 
             "message": "Starting deployment preparation...", "created_at": base_time},
            {"run_id": run_id, "agent_name": "DeploymentAgent", "log_level": "INFO", 
             "message": "Generating FastAPI wrapper code...", "created_at": base_time + timedelta(seconds=5)},
            {"run_id": run_id, "agent_name": "DeploymentAgent", "log_level": "INFO", 
             "message": "Created Pydantic models for request/response validation", "created_at": base_time + timedelta(seconds=10)},
            {"run_id": run_id, "agent_name": "DeploymentAgent", "log_level": "INFO", 
             "message": "Generated endpoints: /predict, /health, /docs", "created_at": base_time + timedelta(seconds=15)},
            {"run_id": run_id, "agent_name": "DeploymentAgent", "log_level": "INFO", 
             "message": "Creating Dockerfile for containerization...", "created_at": base_time + timedelta(seconds=20)},
            {"run_id": run_id, "agent_name": "DeploymentAgent", "log_level": "INFO", 
             "message": "Deployment agent completed successfully", "created_at": base_time + timedelta(seconds=35)}
        ]
    
    def _generate_report_logs(self, run_id: str, base_time: datetime) -> List[Dict]:
        """Generate report generation agent logs."""
        return [
            {"run_id": run_id, "agent_name": "ReportGenerationAgent", "log_level": "INFO", 
             "message": "Starting report generation...", "created_at": base_time},
            {"run_id": run_id, "agent_name": "ReportGenerationAgent", "log_level": "INFO", 
             "message": "Analyzing all previous agent outputs...", "created_at": base_time + timedelta(seconds=5)},
            {"run_id": run_id, "agent_name": "ReportGenerationAgent", "log_level": "INFO", 
             "message": "Generating comprehensive ML report...", "created_at": base_time + timedelta(seconds=10)},
            {"run_id": run_id, "agent_name": "ReportGenerationAgent", "log_level": "INFO", 
             "message": "Extracted key insights about model performance", "created_at": base_time + timedelta(seconds=20)},
            {"run_id": run_id, "agent_name": "ReportGenerationAgent", "log_level": "INFO", 
             "message": "Created prioritized recommendations", "created_at": base_time + timedelta(seconds=25)},
            {"run_id": run_id, "agent_name": "ReportGenerationAgent", "log_level": "INFO", 
             "message": "Report generation agent completed successfully", "created_at": base_time + timedelta(seconds=35)}
        ]


# Global simulation service instance
simulation_service = SimulationService()
