"""Training Agent for AutoML model training."""

from typing import Any, Dict, List

import pandas as pd
from autogluon.tabular import TabularPredictor

from src.agents.base import BaseAgent
from src.services.llm import OllamaLLMService
from src.services.prompts import prompts
from src.services.storage import StorageService


class TrainingAgent(BaseAgent):
    """Agent for automated model training using AutoGluon."""

    def __init__(self, llm_service: OllamaLLMService, storage: StorageService) -> None:
        super().__init__(llm_service)
        self.storage = storage

    @property
    def name(self) -> str:
        return "TrainingAgent"

    async def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Execute model training workflow."""
        await self.log(state["run_id"], "INFO", "Starting model training...")
        
        train_uri = state.get("train_uri")
        if not train_uri:
            raise ValueError("Training data URI is required")
        
        # Load training data
        await self.log(state["run_id"], "INFO", "Loading training data...")
        train_df = await self.storage.load_dataframe(train_uri)
        await self.log(state["run_id"], "INFO", f"Training data loaded: {train_df.shape}")
        
        # Get target column
        target_col = state["metadata"].get("transformer", {}).get("target", train_df.columns[-1])
        await self.log(state["run_id"], "INFO", f"Target column: {target_col}")
        
        # Select algorithms using LLM
        await self.log(state["run_id"], "INFO", "Selecting ML algorithms with LLM...")
        algorithms = await self._select_algorithms(state, len(train_df))
        await self.log(state["run_id"], "INFO", f"Selected algorithms: {', '.join(algorithms)}")
        
        # Train models with AutoGluon
        await self.log(state["run_id"], "INFO", f"Training models with AutoGluon (task: {state['task_type']})...")
        predictor, leaderboard = await self._train_autogluon(
            train_df, target_col, state["task_type"], 
            algorithms, state.get("preferences", {})
        )
        
        best_model = leaderboard.iloc[0]["model"] if leaderboard is not None else "unknown"
        await self.log(state["run_id"], "INFO", f"Training complete! Best model: {best_model}")
        
        # Save model
        model_uri = await self.storage.save_model(predictor, state["run_id"], "model.pkl")
        await self.log(state["run_id"], "INFO", f"Model saved to {model_uri}")
        
        # Update state
        state["model_uri"] = model_uri
        state["metadata"]["training"] = {
            "algorithms": algorithms,
            "leaderboard": leaderboard.to_dict() if leaderboard is not None else {},
            "best_model": best_model,
        }
        
        return state

    async def _select_algorithms(self, state: Dict, dataset_size: int) -> List[str]:
        """Select algorithms using LLM."""
        prompt = prompts.algorithm_selection(
            task_type=state["task_type"],
            domain=state.get("domain", "general"),
            dataset_size=dataset_size,
            n_features=state["metadata"].get("n_features", 10),
            budget_minutes=state.get("preferences", {}).get("training_budget_minutes", 20)
        )
        
        try:
            result = await self.llm.predict_json(prompt)
            algorithms = result.get("algorithms", [])
            return algorithms[:5]  # Top 5
        except:
            # Default algorithms
            if state["task_type"] == "classification":
                return ["GBM", "CAT", "XGB", "RF", "NN_TORCH"]
            else:
                return ["GBM", "CAT", "XGB", "RF", "NN_TORCH"]

    async def _train_autogluon(
        self, train_df: pd.DataFrame, target: str, task_type: str,
        algorithms: List[str], preferences: Dict
    ) -> tuple:
        """Train models using AutoGluon."""
        # Map task type
        problem_type = "binary" if task_type == "classification" else "regression"
        
        # Get metric
        metric = preferences.get("primary_metric", "auto")
        
        # Get time budget
        time_limit = preferences.get("training_budget_minutes", 20) * 60
        
        try:
            # Create predictor
            predictor = TabularPredictor(
                label=target,
                problem_type=problem_type,
                eval_metric=metric if metric != "auto" else None
            )
            
            # Map algorithm names to AutoGluon format
            hyperparameters = self._map_algorithms(algorithms)
            
            # Train
            predictor.fit(
                train_df,
                time_limit=time_limit,
                presets="best_quality",
                hyperparameters=hyperparameters,
                num_bag_folds=5,
                num_stack_levels=1,
            )
            
            # Get leaderboard
            leaderboard = predictor.leaderboard()
            
            return predictor, leaderboard
            
        except Exception as e:
            print(f"AutoGluon training failed: {e}")
            # Fallback to simple training
            predictor = TabularPredictor(label=target, problem_type=problem_type)
            predictor.fit(train_df, time_limit=time_limit, presets="medium_quality")
            leaderboard = predictor.leaderboard()
            return predictor, leaderboard

    def _map_algorithms(self, algorithms: List[str]) -> Dict:
        """Map algorithm names to AutoGluon hyperparameters."""
        hyperparameters = {}
        
        algo_mapping = {
            "XGBoost": "GBM",
            "LightGBM": "GBM",
            "CatBoost": "CAT",
            "RandomForest": "RF",
            "LogisticRegression": "LR",
            "LinearRegression": "LR",
            "NeuralNetwork": "NN_TORCH",
        }
        
        for algo in algorithms:
            mapped = algo_mapping.get(algo, algo)
            hyperparameters[mapped] = {}
        
        return hyperparameters

    async def prepare_approval_data(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Prepare data for user approval after model selection.
        
        Shows recommended algorithms with justifications and training time estimates.
        """
        from src.models.schemas import ApprovalOption
        
        # Get selected algorithms
        algorithms = state["metadata"].get("training", {}).get("algorithms", [])
        
        # Get dataset info
        dataset_size = state["metadata"].get("n_samples", 0)
        n_features = state["metadata"].get("n_features", 0)
        
        # Prepare algorithm details
        algorithm_details = []
        for algo in algorithms:
            details = {
                "name": algo,
                "description": self._get_algorithm_description(algo),
                "estimated_time_minutes": self._estimate_training_time(algo, dataset_size, n_features),
                "strengths": self._get_algorithm_strengths(algo),
                "weaknesses": self._get_algorithm_weaknesses(algo)
            }
            algorithm_details.append(details)
        
        # Prepare approval data
        approval_data = {
            "type": "model_selection",
            "data": {
                "task_type": state["task_type"],
                "domain": state.get("domain", "general"),
                "dataset_info": {
                    "n_samples": dataset_size,
                    "n_features": n_features
                },
                "selected_algorithms": algorithm_details,
                "training_budget_minutes": state.get("preferences", {}).get("training_budget_minutes", 20),
                "primary_metric": state.get("preferences", {}).get("primary_metric", "auto")
            },
            "options": [
                ApprovalOption(
                    label="Approve Training",
                    value="approve",
                    description="Start training with selected algorithms",
                    is_default=True
                ),
                ApprovalOption(
                    label="Modify Selection",
                    value="reject",
                    description="Change algorithm selection or training parameters"
                ),
                ApprovalOption(
                    label="Skip Training",
                    value="skip",
                    description="Skip model training step"
                )
            ]
        }
        
        return approval_data
    
    async def apply_user_modifications(
        self,
        state: Dict[str, Any],
        modifications: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Apply user modifications to model selection.
        
        Allows users to:
        - Change selected algorithms
        - Adjust training budget
        - Modify primary metric
        """
        # Update algorithms if provided
        if "algorithms" in modifications:
            if "training" not in state["metadata"]:
                state["metadata"]["training"] = {}
            state["metadata"]["training"]["algorithms"] = modifications["algorithms"]
        
        # Update training budget
        if "training_budget_minutes" in modifications:
            if "preferences" not in state:
                state["preferences"] = {}
            state["preferences"]["training_budget_minutes"] = modifications["training_budget_minutes"]
        
        # Update primary metric
        if "primary_metric" in modifications:
            if "preferences" not in state:
                state["preferences"] = {}
            state["preferences"]["primary_metric"] = modifications["primary_metric"]
        
        return state
    
    def _get_algorithm_description(self, algo: str) -> str:
        """Get description for an algorithm."""
        descriptions = {
            "GBM": "Gradient Boosting Machine - Ensemble method that builds trees sequentially",
            "CAT": "CatBoost - Gradient boosting optimized for categorical features",
            "XGB": "XGBoost - Highly optimized gradient boosting implementation",
            "RF": "Random Forest - Ensemble of decision trees with bagging",
            "NN_TORCH": "Neural Network - Deep learning model using PyTorch",
            "LR": "Linear/Logistic Regression - Simple linear model",
            "KNN": "K-Nearest Neighbors - Instance-based learning algorithm"
        }
        return descriptions.get(algo, f"{algo} - Machine learning algorithm")
    
    def _get_algorithm_strengths(self, algo: str) -> List[str]:
        """Get strengths of an algorithm."""
        strengths = {
            "GBM": ["High accuracy", "Handles mixed data types", "Feature importance"],
            "CAT": ["Excellent with categorical data", "Fast training", "Built-in regularization"],
            "XGB": ["Very fast", "Highly accurate", "Handles missing values"],
            "RF": ["Robust to overfitting", "Works well out-of-box", "Parallel training"],
            "NN_TORCH": ["Captures complex patterns", "Flexible architecture", "State-of-art performance"],
            "LR": ["Fast training", "Interpretable", "Low memory usage"],
            "KNN": ["Simple", "No training phase", "Works with any distance metric"]
        }
        return strengths.get(algo, ["General purpose algorithm"])
    
    def _get_algorithm_weaknesses(self, algo: str) -> List[str]:
        """Get weaknesses of an algorithm."""
        weaknesses = {
            "GBM": ["Can overfit", "Sensitive to hyperparameters", "Sequential training"],
            "CAT": ["Memory intensive", "Slower than XGBoost", "Less community support"],
            "XGB": ["Can overfit", "Requires tuning", "Memory intensive"],
            "RF": ["Can be slow on large datasets", "Less accurate than boosting", "Large model size"],
            "NN_TORCH": ["Requires lots of data", "Long training time", "Hard to interpret"],
            "LR": ["Assumes linearity", "Limited expressiveness", "Poor with complex patterns"],
            "KNN": ["Slow predictions", "Sensitive to scale", "Curse of dimensionality"]
        }
        return weaknesses.get(algo, ["May not suit all problems"])
    
    def _estimate_training_time(self, algo: str, n_samples: int, n_features: int) -> float:
        """Estimate training time in minutes for an algorithm."""
        # Simple heuristic based on algorithm complexity
        complexity_factors = {
            "GBM": 2.0,
            "CAT": 2.5,
            "XGB": 1.5,
            "RF": 1.0,
            "NN_TORCH": 5.0,
            "LR": 0.1,
            "KNN": 0.05
        }
        
        factor = complexity_factors.get(algo, 1.0)
        
        # Base time estimate (very rough)
        base_time = (n_samples * n_features) / 1000000  # minutes
        estimated_time = base_time * factor
        
        # Clamp between reasonable bounds
        return max(0.5, min(estimated_time, 30.0))
