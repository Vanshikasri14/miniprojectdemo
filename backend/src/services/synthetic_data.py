"""Synthetic data generation service using SDV."""

from typing import Any, Dict, List

import pandas as pd
from sdv.metadata import SingleTableMetadata
from sdv.single_table import GaussianCopulaSynthesizer


class SyntheticDataGenerator:
    """Generator for creating synthetic tabular data."""

    def __init__(self) -> None:
        """Initialize synthetic data generator."""
        pass

    async def generate(
        self,
        schema_hint: Dict[str, Any],
        n_rows: int = 10000,
        method: str = "gaussian_copula"
    ) -> pd.DataFrame:
        """
        Generate synthetic data based on schema hint.

        Args:
            schema_hint: Schema specification with columns and types
            n_rows: Number of rows to generate
            method: Generation method

        Returns:
            pd.DataFrame: Generated synthetic data
        """
        # Create sample data based on schema
        sample_data = self._create_sample_from_schema(schema_hint)
        
        # Create metadata
        metadata = SingleTableMetadata()
        metadata.detect_from_dataframe(sample_data)
        
        # Apply schema hints to metadata
        if "columns" in schema_hint:
            for col_spec in schema_hint["columns"]:
                col_name = col_spec["name"]
                col_type = col_spec.get("type", "float")
                
                if col_type == "binary":
                    metadata.update_column(col_name, sdtype="categorical")
                elif col_type == "int":
                    metadata.update_column(col_name, sdtype="numerical")
                elif col_type == "float":
                    metadata.update_column(col_name, sdtype="numerical")
                elif col_type == "categorical":
                    metadata.update_column(col_name, sdtype="categorical")
        
        # Create synthesizer
        if method == "gaussian_copula":
            synthesizer = GaussianCopulaSynthesizer(metadata)
        else:
            synthesizer = GaussianCopulaSynthesizer(metadata)
        
        # Fit on sample data
        synthesizer.fit(sample_data)
        
        # Generate synthetic data
        synthetic_data = synthesizer.sample(num_rows=n_rows)
        
        # Apply imbalance ratio if specified
        if "imbalance_ratio" in schema_hint:
            target_col = self._find_target_column(schema_hint)
            if target_col:
                synthetic_data = self._apply_imbalance(
                    synthetic_data,
                    target_col,
                    schema_hint["imbalance_ratio"]
                )
        
        return synthetic_data

    def _create_sample_from_schema(self, schema_hint: Dict[str, Any]) -> pd.DataFrame:
        """Create a small sample dataset from schema specification."""
        import numpy as np
        
        n_samples = 100
        data = {}
        
        if "columns" in schema_hint:
            for col_spec in schema_hint["columns"]:
                col_name = col_spec["name"]
                col_type = col_spec.get("type", "float")
                
                if col_type == "int":
                    range_min = col_spec.get("range", [0, 100])[0]
                    range_max = col_spec.get("range", [0, 100])[1]
                    data[col_name] = np.random.randint(range_min, range_max, n_samples)
                
                elif col_type == "float":
                    range_min = col_spec.get("range", [0.0, 1.0])[0]
                    range_max = col_spec.get("range", [0.0, 1.0])[1]
                    data[col_name] = np.random.uniform(range_min, range_max, n_samples)
                
                elif col_type == "binary":
                    data[col_name] = np.random.choice([0, 1], n_samples)
                
                elif col_type == "categorical":
                    categories = col_spec.get("categories", ["A", "B", "C"])
                    data[col_name] = np.random.choice(categories, n_samples)
        
        return pd.DataFrame(data)

    def _find_target_column(self, schema_hint: Dict[str, Any]) -> str:
        """Find the target column from schema hint."""
        if "columns" in schema_hint:
            for col_spec in schema_hint["columns"]:
                if col_spec.get("is_target", False):
                    return col_spec["name"]
                # Assume last binary column is target
                if col_spec.get("type") == "binary":
                    return col_spec["name"]
        return ""

    def _apply_imbalance(
        self,
        df: pd.DataFrame,
        target_col: str,
        imbalance_ratio: float
    ) -> pd.DataFrame:
        """Apply class imbalance to target column."""
        # Separate classes
        class_0 = df[df[target_col] == 0]
        class_1 = df[df[target_col] == 1]
        
        # Calculate desired counts
        total = len(df)
        n_minority = int(total * imbalance_ratio)
        n_majority = total - n_minority
        
        # Resample
        if len(class_1) < len(class_0):
            # Class 1 is minority
            class_1_sampled = class_1.sample(n=min(n_minority, len(class_1)), replace=True)
            class_0_sampled = class_0.sample(n=min(n_majority, len(class_0)), replace=True)
        else:
            # Class 0 is minority
            class_0_sampled = class_0.sample(n=min(n_minority, len(class_0)), replace=True)
            class_1_sampled = class_1.sample(n=min(n_majority, len(class_1)), replace=True)
        
        # Combine and shuffle
        result = pd.concat([class_0_sampled, class_1_sampled])
        return result.sample(frac=1.0).reset_index(drop=True)

    async def generate_from_existing(
        self,
        df: pd.DataFrame,
        n_rows: int = 10000,
        method: str = "gaussian_copula"
    ) -> pd.DataFrame:
        """
        Generate synthetic data based on existing dataset.

        Args:
            df: Existing dataset to learn from
            n_rows: Number of rows to generate
            method: Generation method

        Returns:
            pd.DataFrame: Generated synthetic data
        """
        # Create metadata
        metadata = SingleTableMetadata()
        metadata.detect_from_dataframe(df)
        
        # Create synthesizer
        if method == "gaussian_copula":
            synthesizer = GaussianCopulaSynthesizer(metadata)
        else:
            synthesizer = GaussianCopulaSynthesizer(metadata)
        
        # Fit and generate
        synthesizer.fit(df)
        synthetic_data = synthesizer.sample(num_rows=n_rows)
        
        return synthetic_data
