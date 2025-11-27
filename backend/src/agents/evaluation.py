"""Evaluation Agent for model evaluation and explainability."""

from typing import Any, Dict

import pandas as pd
import numpy as np
from sklearn.metrics import (
    accuracy_score, f1_score, precision_score, recall_score, roc_auc_score,
    confusion_matrix, mean_squared_error, mean_absolute_error, r2_score
)
import matplotlib.pyplot as plt
import seaborn as sns

from src.agents.base import BaseAgent
from src.services.llm import OllamaLLMService
from src.services.prompts import prompts
from src.services.storage import StorageService


class EvaluationAgent(BaseAgent):
    """Agent for model evaluation and explainability."""

    def __init__(self, llm_service: OllamaLLMService, storage: StorageService) -> None:
        super().__init__(llm_service)
        self.storage = storage

    @property
    def name(self) -> str:
        return "EvaluationAgent"

    async def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Execute model evaluation workflow."""
        await self.log(state["run_id"], "INFO", "Starting model evaluation...")
        
        test_uri = state.get("test_uri")
        model_uri = state.get("model_uri")
        
        if not test_uri or not model_uri:
            raise ValueError("Test data and model URIs are required")
        
        # Load data and model
        await self.log(state["run_id"], "INFO", "Loading test data and trained model...")
        test_df = await self.storage.load_dataframe(test_uri)
        model = await self.storage.load_model(model_uri)
        await self.log(state["run_id"], "INFO", f"Test data loaded: {test_df.shape}")
        
        # Get target
        target_col = state["metadata"].get("transformer", {}).get("target", test_df.columns[-1])
        
        # Make predictions
        await self.log(state["run_id"], "INFO", "Making predictions on test set...")
        X_test = test_df.drop(columns=[target_col])
        y_true = test_df[target_col]
        y_pred = model.predict(X_test)
        await self.log(state["run_id"], "INFO", f"Predictions generated for {len(y_pred)} samples")
        
        # Compute metrics
        await self.log(state["run_id"], "INFO", "Computing evaluation metrics...")
        metrics = self._compute_metrics(y_true, y_pred, state["task_type"])
        metric_summary = ", ".join([f"{k}={v:.4f}" for k, v in list(metrics.items())[:3]])
        await self.log(state["run_id"], "INFO", f"Metrics computed: {metric_summary}")
        
        # Generate plots
        await self.log(state["run_id"], "INFO", "Generating evaluation plots...")
        plots = await self._generate_plots(y_true, y_pred, state)
        await self.log(state["run_id"], "INFO", f"Generated {len(plots)} evaluation plots")
        
        # Generate model card using LLM
        await self.log(state["run_id"], "INFO", "Generating model card with LLM...")
        model_card_uri = await self._generate_model_card(state, metrics)
        await self.log(state["run_id"], "INFO", "Model card generated successfully")
        
        # Update state
        state["evaluation"] = metrics
        state["metadata"]["evaluation_plots"] = plots
        state["metadata"]["model_card"] = model_card_uri
        
        return state

    def _compute_metrics(self, y_true, y_pred, task_type: str) -> Dict:
        """Compute evaluation metrics."""
        if task_type == "classification":
            return {
                "accuracy": float(accuracy_score(y_true, y_pred)),
                "f1": float(f1_score(y_true, y_pred, average="weighted")),
                "precision": float(precision_score(y_true, y_pred, average="weighted", zero_division=0)),
                "recall": float(recall_score(y_true, y_pred, average="weighted")),
            }
        else:  # regression
            return {
                "rmse": float(np.sqrt(mean_squared_error(y_true, y_pred))),
                "mae": float(mean_absolute_error(y_true, y_pred)),
                "r2": float(r2_score(y_true, y_pred)),
            }

    async def _generate_plots(self, y_true, y_pred, state: Dict) -> Dict[str, str]:
        """Generate evaluation plots."""
        plots = {}
        
        try:
            if state["task_type"] == "classification":
                # Confusion matrix
                cm = confusion_matrix(y_true, y_pred)
                plt.figure(figsize=(8, 6))
                sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
                plt.title('Confusion Matrix')
                plt.ylabel('True Label')
                plt.xlabel('Predicted Label')
                
                # Save plot
                plot_path = f"/tmp/confusion_matrix_{state['run_id']}.png"
                plt.savefig(plot_path)
                plt.close()
                
                # Upload to storage
                with open(plot_path, 'rb') as f:
                    plot_uri = await self.storage.save_bytes(
                        f.read(), state["run_id"], "confusion_matrix.png"
                    )
                plots["confusion_matrix"] = plot_uri
            
            else:  # regression
                # Actual vs Predicted
                plt.figure(figsize=(8, 6))
                plt.scatter(y_true, y_pred, alpha=0.5)
                plt.plot([y_true.min(), y_true.max()], [y_true.min(), y_true.max()], 'r--', lw=2)
                plt.xlabel('Actual')
                plt.ylabel('Predicted')
                plt.title('Actual vs Predicted')
                
                plot_path = f"/tmp/actual_vs_pred_{state['run_id']}.png"
                plt.savefig(plot_path)
                plt.close()
                
                with open(plot_path, 'rb') as f:
                    plot_uri = await self.storage.save_bytes(
                        f.read(), state["run_id"], "actual_vs_predicted.png"
                    )
                plots["actual_vs_predicted"] = plot_uri
        
        except Exception as e:
            print(f"Plot generation failed: {e}")
        
        return plots

    async def _generate_model_card(self, state: Dict, metrics: Dict) -> str:
        """Generate model card using LLM."""
        prompt = prompts.model_card_generation(
            problem_statement=state.get("problem_statement", ""),
            task_type=state["task_type"],
            domain=state.get("domain", "general"),
            best_model=state["metadata"].get("training", {}).get("best_model", "unknown"),
            metrics=metrics,
            training_details=state["metadata"].get("training", {})
        )
        
        try:
            model_card = await self.llm.predict(prompt)
            card_uri = await self.storage.save_text(
                model_card, state["run_id"], "model_card.md"
            )
            return card_uri
        except Exception as e:
            print(f"Model card generation failed: {e}")
            # Create simple model card
            simple_card = f"""# Model Card

## Model: {state['metadata'].get('training', {}).get('best_model', 'unknown')}

## Metrics
{metrics}

## Task Type
{state['task_type']}
"""
            card_uri = await self.storage.save_text(
                simple_card, state["run_id"], "model_card.md"
            )
            return card_uri
