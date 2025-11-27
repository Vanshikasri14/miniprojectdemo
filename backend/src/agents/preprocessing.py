"""Data Preprocessing Agent for cleaning and preparing data."""

from typing import Any, Dict, Tuple

import pandas as pd
from sklearn.impute import SimpleImputer, KNNImputer
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler, LabelEncoder, OneHotEncoder
from sklearn.model_selection import train_test_split
from imblearn.over_sampling import SMOTE, ADASYN
from imblearn.under_sampling import RandomUnderSampler
import joblib

from src.agents.base import BaseAgent
from src.services.llm import OllamaLLMService
from src.services.prompts import prompts
from src.services.storage import StorageService
from src.utils.data_profiling import DataProfiler


class PreprocessingAgent(BaseAgent):
    """Agent for data preprocessing and preparation."""

    def __init__(self, llm_service: OllamaLLMService, storage: StorageService) -> None:
        super().__init__(llm_service)
        self.storage = storage
        self.profiler = DataProfiler()

    @property
    def name(self) -> str:
        return "PreprocessingAgent"

    async def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Execute preprocessing workflow."""
        await self.log(state["run_id"], "INFO", "Starting data preprocessing...")
        
        dataset_uri = state.get("dataset_uri")
        if not dataset_uri:
            raise ValueError("Dataset URI is required")

        # Load dataset
        await self.log(state["run_id"], "INFO", f"Loading dataset from {dataset_uri}")
        df = await self.storage.load_dataframe(dataset_uri)
        await self.log(state["run_id"], "INFO", f"Dataset loaded: {df.shape[0]} rows, {df.shape[1]} columns")
        
        # Profile data
        profile = self.profiler.profile(df)
        await self.log(state["run_id"], "INFO", f"Data profiled: {profile.get('missing_percentage', 0):.1f}% missing values")
        
        # Determine preprocessing strategy using LLM
        await self.log(state["run_id"], "INFO", "Determining preprocessing strategy with LLM...")
        strategy = await self._determine_strategy(profile, state["task_type"])
        await self.log(state["run_id"], "INFO", f"Preprocessing strategy determined: {strategy.get('approach', 'standard')}")
        
        # Apply preprocessing
        await self.log(state["run_id"], "INFO", "Applying preprocessing transformations...")
        train_df, test_df, transformer = await self._preprocess(df, strategy, state)
        await self.log(state["run_id"], "INFO", f"Preprocessing complete: train={train_df.shape}, test={test_df.shape}")
        
        # Save artifacts
        train_uri = await self.storage.save_dataframe(train_df, state["run_id"], "train.parquet")
        test_uri = await self.storage.save_dataframe(test_df, state["run_id"], "test.parquet")
        transformer_uri = await self.storage.save_transformer(transformer, state["run_id"])
        
        # Update state
        state["train_uri"] = train_uri
        state["test_uri"] = test_uri
        state["metadata"]["transformer_uri"] = transformer_uri
        state["metadata"]["preprocessing_summary"] = {
            "n_train": len(train_df),
            "n_test": len(test_df),
            "n_features": len(train_df.columns) - 1,
            "strategy": strategy
        }
        
        return state

    async def _determine_strategy(self, profile: Dict, task_type: str) -> Dict:
        """Determine preprocessing strategy using LLM."""
        prompt = prompts.preprocessing_strategy(profile, task_type)
        return await self.llm.predict_json(prompt)

    async def _preprocess(self, df: pd.DataFrame, strategy: Dict, state: Dict) -> Tuple:
        """Apply preprocessing transformations."""
        # Detect target column
        target = self.profiler.detect_target_column(df, state["task_type"])
        
        # Separate features and target
        X = df.drop(columns=[target])
        y = df[target]
        
        # Handle missing values
        X = self._handle_missing(X, strategy.get("missing", "median"))
        
        # Encode categorical variables
        X, encoders = self._encode_categorical(X, strategy.get("encoding", "onehot"))
        
        # Scale features
        X, scaler = self._scale_features(X, strategy.get("scaling", "standard"))
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=strategy.get("split", {}).get("test_size", 0.2),
            random_state=42, stratify=y if state["task_type"] == "classification" else None
        )
        
        # Handle imbalance for classification
        if state["task_type"] == "classification" and strategy.get("imbalance") != "none":
            X_train, y_train = self._handle_imbalance(X_train, y_train, strategy.get("imbalance", "smote"))
        
        # Combine back
        train_df = pd.concat([X_train, y_train.reset_index(drop=True)], axis=1)
        test_df = pd.concat([X_test, y_test.reset_index(drop=True)], axis=1)
        
        # Store transformer
        transformer = {"encoders": encoders, "scaler": scaler, "target": target}
        
        return train_df, test_df, transformer

    def _handle_missing(self, X: pd.DataFrame, method: str) -> pd.DataFrame:
        """Handle missing values."""
        if method == "median":
            imputer = SimpleImputer(strategy="median")
        elif method == "mode":
            imputer = SimpleImputer(strategy="most_frequent")
        elif method == "knn":
            imputer = KNNImputer(n_neighbors=5)
        else:
            return X
        
        numeric_cols = X.select_dtypes(include=["number"]).columns
        if len(numeric_cols) > 0:
            X[numeric_cols] = imputer.fit_transform(X[numeric_cols])
        return X

    def _encode_categorical(self, X: pd.DataFrame, method: str) -> Tuple:
        """Encode categorical variables."""
        encoders = {}
        cat_cols = X.select_dtypes(include=["object", "category"]).columns
        
        for col in cat_cols:
            if method == "onehot":
                encoder = OneHotEncoder(sparse_output=False, handle_unknown="ignore")
                encoded = encoder.fit_transform(X[[col]])
                encoded_df = pd.DataFrame(encoded, columns=[f"{col}_{i}" for i in range(encoded.shape[1])])
                X = pd.concat([X.drop(columns=[col]), encoded_df], axis=1)
            else:  # label encoding
                encoder = LabelEncoder()
                X[col] = encoder.fit_transform(X[col].astype(str))
            encoders[col] = encoder
        
        return X, encoders

    def _scale_features(self, X: pd.DataFrame, method: str) -> Tuple:
        """Scale numeric features."""
        if method == "standard":
            scaler = StandardScaler()
        elif method == "minmax":
            scaler = MinMaxScaler()
        elif method == "robust":
            scaler = RobustScaler()
        else:
            return X, None
        
        numeric_cols = X.select_dtypes(include=["number"]).columns
        if len(numeric_cols) > 0:
            X[numeric_cols] = scaler.fit_transform(X[numeric_cols])
        return X, scaler

    def _handle_imbalance(self, X: pd.DataFrame, y: pd.Series, method: str) -> Tuple:
        """Handle class imbalance."""
        try:
            if method == "smote":
                sampler = SMOTE(random_state=42)
            elif method == "adasyn":
                sampler = ADASYN(random_state=42)
            elif method == "undersample":
                sampler = RandomUnderSampler(random_state=42)
            else:
                return X, y
            
            X_resampled, y_resampled = sampler.fit_resample(X, y)
            return pd.DataFrame(X_resampled, columns=X.columns), pd.Series(y_resampled, name=y.name)
        except Exception as e:
            print(f"Imbalance handling failed: {e}")
            return X, y


    async def prepare_approval_data(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Prepare data for user approval after preprocessing.

        Args:
            state: Current workflow state

        Returns:
            Dict with approval data
        """
        from src.models.schemas import ApprovalOption

        # Get preprocessing summary
        preprocessing_summary = state.get("metadata", {}).get("preprocessing_summary", {})
        strategy = preprocessing_summary.get("strategy", {})
        
        # Load train data for preview
        train_uri = state.get("train_uri")
        before_after = None
        
        if train_uri:
            try:
                train_df = await self.storage.load_dataframe(train_uri)
                
                # Create before/after comparison
                before_after = {
                    "train_shape": {"rows": preprocessing_summary.get("n_train", 0), "columns": preprocessing_summary.get("n_features", 0) + 1},
                    "test_shape": {"rows": preprocessing_summary.get("n_test", 0), "columns": preprocessing_summary.get("n_features", 0) + 1},
                    "sample_rows": train_df.head(5).to_dict(orient="records"),
                    "columns": list(train_df.columns),
                    "dtypes": {col: str(dtype) for col, dtype in train_df.dtypes.items()}
                }
            except Exception as e:
                await self.log(
                    state["run_id"],
                    "ERROR",
                    f"Failed to load train data for approval: {str(e)}"
                )
        
        # Prepare preprocessing plan description
        preprocessing_plan = {
            "missing_value_strategy": strategy.get("missing_value_strategy", "mean imputation"),
            "scaling_method": strategy.get("scaling_method", "standard scaling"),
            "encoding_method": strategy.get("encoding_method", "one-hot encoding"),
            "outlier_handling": strategy.get("outlier_handling", "none"),
            "feature_selection": strategy.get("feature_selection", "none"),
            "class_balancing": strategy.get("class_balancing", "none")
        }
        
        # Prepare approval options
        options = [
            ApprovalOption(
                label="Apply Preprocessing",
                value="approve",
                description="Use this preprocessing configuration",
                is_default=True
            ),
            ApprovalOption(
                label="Modify Configuration",
                value="reject",
                description="Change preprocessing parameters"
            ),
            ApprovalOption(
                label="Skip Preprocessing",
                value="skip",
                description="Use raw data without preprocessing"
            )
        ]
        
        return {
            "type": "config_review",
            "data": {
                "preprocessing_plan": preprocessing_plan,
                "before_after": before_after,
                "summary": preprocessing_summary,
                "detected_issues": {
                    "missing_values": strategy.get("missing_percentage", 0),
                    "outliers_detected": strategy.get("outliers_detected", False),
                    "class_imbalance": strategy.get("class_imbalance", False)
                }
            },
            "options": options
        }

    async def apply_user_modifications(
        self,
        state: Dict[str, Any],
        modifications: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Apply user modifications to preprocessing configuration.

        Args:
            state: Current workflow state
            modifications: User modifications

        Returns:
            Updated state
        """
        # Apply modifications to preprocessing strategy
        if "preprocessing_config" in modifications:
            if "metadata" not in state:
                state["metadata"] = {}
            
            # Update strategy in metadata
            current_summary = state["metadata"].get("preprocessing_summary", {})
            current_strategy = current_summary.get("strategy", {})
            
            # Merge user modifications
            current_strategy.update(modifications["preprocessing_config"])
            current_summary["strategy"] = current_strategy
            state["metadata"]["preprocessing_summary"] = current_summary
            
            await self.log(
                state["run_id"],
                "INFO",
                "Applying user modifications to preprocessing configuration"
            )
        
        # Update any other parameters
        for key, value in modifications.items():
            if key != "preprocessing_config":
                state[key] = value
        
        return state
