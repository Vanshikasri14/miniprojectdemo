"""Feature Engineering Agent for creating and selecting features."""

from typing import Any, Dict, List

import pandas as pd
import numpy as np
from sklearn.preprocessing import PolynomialFeatures
from sklearn.feature_selection import SelectKBest, f_classif, f_regression

from src.agents.base import BaseAgent
from src.services.llm import OllamaLLMService
from src.services.prompts import prompts
from src.services.storage import StorageService


class FeatureEngineeringAgent(BaseAgent):
    """Agent for automated feature engineering."""

    def __init__(self, llm_service: OllamaLLMService, storage: StorageService) -> None:
        super().__init__(llm_service)
        self.storage = storage

    @property
    def name(self) -> str:
        return "FeatureEngineeringAgent"

    async def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Execute feature engineering workflow."""
        await self.log(state["run_id"], "INFO", "Starting feature engineering...")
        
        train_uri = state.get("train_uri")
        test_uri = state.get("test_uri")
        
        if not train_uri or not test_uri:
            await self.log(state["run_id"], "INFO", "Skipping feature engineering - no preprocessed data")
            return state
        
        # Load data
        await self.log(state["run_id"], "INFO", "Loading preprocessed data...")
        train_df = await self.storage.load_dataframe(train_uri)
        test_df = await self.storage.load_dataframe(test_uri)
        await self.log(state["run_id"], "INFO", f"Data loaded: {len(train_df.columns)} features")
        
        # Get feature engineering strategies from LLM
        data_info = {
            "n_rows": len(train_df),
            "n_features": len(train_df.columns) - 1,
            "columns": list(train_df.columns),
        }
        
        await self.log(state["run_id"], "INFO", "Requesting feature engineering strategies from LLM...")
        strategies = await self._suggest_strategies(data_info, state["task_type"])
        await self.log(state["run_id"], "INFO", f"LLM suggested {len(strategies)} feature engineering strategies")
        
        # Apply feature engineering
        await self.log(state["run_id"], "INFO", "Applying feature engineering transformations...")
        train_fe, test_fe = self._apply_feature_engineering(
            train_df, test_df, strategies, state
        )
        await self.log(state["run_id"], "INFO", f"Feature engineering complete: {len(train_fe.columns)} features created")
        
        # Save engineered data
        train_uri_fe = await self.storage.save_dataframe(
            train_fe, state["run_id"], "train_fe.parquet"
        )
        test_uri_fe = await self.storage.save_dataframe(
            test_fe, state["run_id"], "test_fe.parquet"
        )
        await self.log(state["run_id"], "INFO", "Feature-engineered data saved")
        
        # Update state
        state["train_uri"] = train_uri_fe
        state["test_uri"] = test_uri_fe
        state["metadata"]["feature_engineering"] = {
            "strategies": strategies,
            "n_features_before": len(train_df.columns) - 1,
            "n_features_after": len(train_fe.columns) - 1,
        }
        
        return state

    async def _suggest_strategies(self, data_info: Dict, task_type: str) -> List[str]:
        """Suggest feature engineering strategies using LLM."""
        prompt = prompts.feature_engineering_suggestions(data_info, task_type)
        try:
            result = await self.llm.predict_json(prompt)
            return result.get("strategies", ["polynomial", "interactions"])
        except:
            return ["polynomial", "interactions"]

    def _apply_feature_engineering(
        self, train_df: pd.DataFrame, test_df: pd.DataFrame, 
        strategies: List[str], state: Dict
    ) -> tuple:
        """Apply feature engineering strategies."""
        # Separate target
        target_col = state["metadata"].get("transformer", {}).get("target", train_df.columns[-1])
        
        X_train = train_df.drop(columns=[target_col])
        y_train = train_df[target_col]
        X_test = test_df.drop(columns=[target_col])
        y_test = test_df[target_col]
        
        # Apply strategies
        if "polynomial" in strategies:
            X_train, X_test = self._create_polynomial_features(X_train, X_test)
        
        if "interactions" in strategies:
            X_train, X_test = self._create_interactions(X_train, X_test)
        
        if "temporal" in strategies:
            X_train, X_test = self._create_temporal_features(X_train, X_test)
        
        # Feature selection
        X_train, X_test = self._select_features(
            X_train, X_test, y_train, state["task_type"]
        )
        
        # Combine back with target
        train_fe = pd.concat([X_train, y_train.reset_index(drop=True)], axis=1)
        test_fe = pd.concat([X_test, y_test.reset_index(drop=True)], axis=1)
        
        return train_fe, test_fe

    def _create_polynomial_features(
        self, X_train: pd.DataFrame, X_test: pd.DataFrame, degree: int = 2
    ) -> tuple:
        """Create polynomial features."""
        numeric_cols = X_train.select_dtypes(include=[np.number]).columns[:5]  # Limit to 5 cols
        
        if len(numeric_cols) == 0:
            return X_train, X_test
        
        poly = PolynomialFeatures(degree=degree, include_bias=False)
        
        train_poly = poly.fit_transform(X_train[numeric_cols])
        test_poly = poly.transform(X_test[numeric_cols])
        
        # Add polynomial features
        poly_cols = [f"poly_{i}" for i in range(train_poly.shape[1])]
        X_train = pd.concat([
            X_train,
            pd.DataFrame(train_poly, columns=poly_cols, index=X_train.index)
        ], axis=1)
        X_test = pd.concat([
            X_test,
            pd.DataFrame(test_poly, columns=poly_cols, index=X_test.index)
        ], axis=1)
        
        return X_train, X_test

    def _create_interactions(
        self, X_train: pd.DataFrame, X_test: pd.DataFrame
    ) -> tuple:
        """Create interaction features."""
        numeric_cols = X_train.select_dtypes(include=[np.number]).columns[:3]
        
        if len(numeric_cols) < 2:
            return X_train, X_test
        
        # Create pairwise interactions
        for i in range(len(numeric_cols)):
            for j in range(i + 1, len(numeric_cols)):
                col1, col2 = numeric_cols[i], numeric_cols[j]
                X_train[f"{col1}_x_{col2}"] = X_train[col1] * X_train[col2]
                X_test[f"{col1}_x_{col2}"] = X_test[col1] * X_test[col2]
        
        return X_train, X_test

    def _create_temporal_features(
        self, X_train: pd.DataFrame, X_test: pd.DataFrame
    ) -> tuple:
        """Create temporal features from datetime columns."""
        datetime_cols = X_train.select_dtypes(include=['datetime64']).columns
        
        for col in datetime_cols:
            X_train[f"{col}_year"] = X_train[col].dt.year
            X_train[f"{col}_month"] = X_train[col].dt.month
            X_train[f"{col}_day"] = X_train[col].dt.day
            X_train[f"{col}_dayofweek"] = X_train[col].dt.dayofweek
            X_train[f"{col}_is_weekend"] = X_train[col].dt.dayofweek.isin([5, 6]).astype(int)
            
            X_test[f"{col}_year"] = X_test[col].dt.year
            X_test[f"{col}_month"] = X_test[col].dt.month
            X_test[f"{col}_day"] = X_test[col].dt.day
            X_test[f"{col}_dayofweek"] = X_test[col].dt.dayofweek
            X_test[f"{col}_is_weekend"] = X_test[col].dt.dayofweek.isin([5, 6]).astype(int)
            
            # Drop original datetime column
            X_train = X_train.drop(columns=[col])
            X_test = X_test.drop(columns=[col])
        
        return X_train, X_test

    def _select_features(
        self, X_train: pd.DataFrame, X_test: pd.DataFrame, 
        y_train: pd.Series, task_type: str, k: int = 50
    ) -> tuple:
        """Select top k features."""
        if len(X_train.columns) <= k:
            return X_train, X_test
        
        # Select only numeric columns for feature selection
        numeric_cols = X_train.select_dtypes(include=[np.number]).columns
        
        if len(numeric_cols) == 0:
            return X_train, X_test
        
        # Choose scoring function based on task type
        score_func = f_classif if task_type == "classification" else f_regression
        
        selector = SelectKBest(score_func=score_func, k=min(k, len(numeric_cols)))
        
        X_train_selected = selector.fit_transform(X_train[numeric_cols], y_train)
        X_test_selected = selector.transform(X_test[numeric_cols])
        
        # Get selected feature names
        selected_features = numeric_cols[selector.get_support()].tolist()
        
        # Keep non-numeric columns and selected numeric columns
        non_numeric_cols = X_train.select_dtypes(exclude=[np.number]).columns.tolist()
        
        X_train_final = pd.concat([
            X_train[non_numeric_cols],
            pd.DataFrame(X_train_selected, columns=selected_features, index=X_train.index)
        ], axis=1)
        
        X_test_final = pd.concat([
            X_test[non_numeric_cols],
            pd.DataFrame(X_test_selected, columns=selected_features, index=X_test.index)
        ], axis=1)
        
        return X_train_final, X_test_final


    async def prepare_approval_data(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare data for user approval after feature engineering."""
        from src.models.schemas import ApprovalOption

        fe_summary = state.get("metadata", {}).get("feature_engineering_summary", {})
        
        # Get feature information
        features_created = fe_summary.get("features_created", [])
        feature_importance = fe_summary.get("feature_importance", {})
        
        options = [
            ApprovalOption(
                label="Use All Features",
                value="approve",
                description="Proceed with all engineered features",
                is_default=True
            ),
            ApprovalOption(
                label="Select Features",
                value="reject",
                description="Choose specific features to use"
            ),
            ApprovalOption(
                label="Skip Feature Engineering",
                value="skip",
                description="Use original features only"
            )
        ]
        
        return {
            "type": "results_review",
            "data": {
                "features_created": features_created,
                "feature_importance": feature_importance,
                "total_features": len(features_created),
                "summary": fe_summary
            },
            "options": options
        }

    async def apply_user_modifications(self, state: Dict[str, Any], modifications: Dict[str, Any]) -> Dict[str, Any]:
        """Apply user modifications to feature selection."""
        if "selected_features" in modifications:
            if "metadata" not in state:
                state["metadata"] = {}
            state["metadata"]["selected_features"] = modifications["selected_features"]
            
            await self.log(state["run_id"], "INFO", f"User selected {len(modifications['selected_features'])} features")
        
        return state
