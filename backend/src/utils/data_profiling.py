"""Data profiling utilities for analyzing datasets."""

from typing import Any, Dict, List

import pandas as pd
import numpy as np


class DataProfiler:
    """Utility for profiling datasets."""

    @staticmethod
    def profile(df: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate comprehensive data profile.

        Args:
            df: DataFrame to profile

        Returns:
            Dict: Profile information
        """
        profile = {
            "n_rows": len(df),
            "n_columns": len(df.columns),
            "columns": {},
            "missing_summary": {},
            "data_quality_score": 0.0,
        }

        # Profile each column
        for col in df.columns:
            profile["columns"][col] = DataProfiler._profile_column(df[col])

        # Missing value summary
        profile["missing_summary"] = DataProfiler._missing_summary(df)

        # Calculate quality score
        profile["data_quality_score"] = DataProfiler._calculate_quality_score(df)

        return profile

    @staticmethod
    def _profile_column(series: pd.Series) -> Dict[str, Any]:
        """Profile a single column."""
        col_profile = {
            "dtype": str(series.dtype),
            "missing_count": int(series.isna().sum()),
            "missing_pct": float(series.isna().sum() / len(series) * 100),
            "unique_count": int(series.nunique()),
            "unique_pct": float(series.nunique() / len(series) * 100),
        }

        # Numeric columns
        if pd.api.types.is_numeric_dtype(series):
            col_profile["type"] = "numeric"
            col_profile["min"] = float(series.min()) if not series.isna().all() else None
            col_profile["max"] = float(series.max()) if not series.isna().all() else None
            col_profile["mean"] = float(series.mean()) if not series.isna().all() else None
            col_profile["median"] = float(series.median()) if not series.isna().all() else None
            col_profile["std"] = float(series.std()) if not series.isna().all() else None

        # Categorical columns
        elif pd.api.types.is_object_dtype(series) or pd.api.types.is_categorical_dtype(series):
            col_profile["type"] = "categorical"
            col_profile["cardinality"] = int(series.nunique())
            
            # Top values
            if not series.isna().all():
                top_values = series.value_counts().head(10)
                col_profile["top_values"] = {
                    str(k): int(v) for k, v in top_values.items()
                }

        # Datetime columns
        elif pd.api.types.is_datetime64_any_dtype(series):
            col_profile["type"] = "datetime"
            if not series.isna().all():
                col_profile["min_date"] = str(series.min())
                col_profile["max_date"] = str(series.max())

        # Boolean columns
        elif pd.api.types.is_bool_dtype(series):
            col_profile["type"] = "boolean"
            if not series.isna().all():
                value_counts = series.value_counts()
                col_profile["true_count"] = int(value_counts.get(True, 0))
                col_profile["false_count"] = int(value_counts.get(False, 0))

        else:
            col_profile["type"] = "unknown"

        return col_profile

    @staticmethod
    def _missing_summary(df: pd.DataFrame) -> Dict[str, Any]:
        """Generate missing value summary."""
        total_cells = df.shape[0] * df.shape[1]
        missing_cells = df.isna().sum().sum()

        return {
            "total_missing": int(missing_cells),
            "missing_pct": float(missing_cells / total_cells * 100),
            "columns_with_missing": int((df.isna().sum() > 0).sum()),
            "complete_rows": int(df.dropna().shape[0]),
        }

    @staticmethod
    def _calculate_quality_score(df: pd.DataFrame) -> float:
        """Calculate overall data quality score (0-1)."""
        score = 1.0

        # Penalize for missing values
        missing_pct = df.isna().sum().sum() / (df.shape[0] * df.shape[1])
        score -= missing_pct * 0.3

        # Penalize for duplicate rows
        duplicate_pct = df.duplicated().sum() / len(df)
        score -= duplicate_pct * 0.2

        # Penalize for constant columns
        constant_cols = sum(df.nunique() == 1)
        constant_pct = constant_cols / len(df.columns)
        score -= constant_pct * 0.2

        return max(0.0, min(1.0, score))

    @staticmethod
    def detect_target_column(df: pd.DataFrame, task_type: str) -> str:
        """
        Detect likely target column based on task type.

        Args:
            df: DataFrame
            task_type: ML task type

        Returns:
            str: Likely target column name
        """
        # Common target column names
        target_keywords = {
            "classification": ["target", "label", "class", "category", "outcome"],
            "regression": ["target", "value", "price", "amount", "score"],
        }

        keywords = target_keywords.get(task_type, ["target", "label"])

        # Check for keyword matches
        for col in df.columns:
            col_lower = col.lower()
            if any(keyword in col_lower for keyword in keywords):
                return col

        # For classification, look for binary or low-cardinality columns
        if task_type == "classification":
            for col in df.columns:
                if df[col].nunique() <= 20:  # Low cardinality
                    return col

        # Default to last column
        return df.columns[-1]
