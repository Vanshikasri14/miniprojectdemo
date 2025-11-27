"""HuggingFace Datasets client for dataset search and loading."""

import os
from typing import Dict, List, Optional

from datasets import load_dataset, list_datasets
import pandas as pd

from src.config import settings


class HuggingFaceClient:
    """Client for interacting with HuggingFace Datasets."""

    def __init__(self) -> None:
        """Initialize HuggingFace client."""
        self.token = settings.HUGGINGFACE_TOKEN
        
        # Set token if available
        if self.token:
            os.environ["HF_TOKEN"] = self.token

    async def search(
        self,
        keywords: List[str],
        task_type: Optional[str] = None,
        max_results: int = 10
    ) -> List[Dict]:
        """
        Search for datasets on HuggingFace using API.

        Args:
            keywords: List of search keywords
            task_type: ML task type filter
            max_results: Maximum number of results

        Returns:
            List[Dict]: List of dataset metadata
        """
        try:
            import httpx
            
            # Use HuggingFace API for search instead of list_datasets()
            search_query = " ".join(keywords)
            
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    "https://huggingface.co/api/datasets",
                    params={
                        "search": search_query,
                        "limit": max_results
                    }
                )
                
                if response.status_code != 200:
                    print(f"HuggingFace API returned {response.status_code}")
                    return []
                
                datasets = response.json()
                
                # Convert to our format
                results = []
                for dataset in datasets[:max_results]:
                    metadata = {
                        "name": dataset.get("id", "unknown"),
                        "title": dataset.get("id", "unknown").split("/")[-1],
                        "source": "huggingface",
                        "uri": f"https://huggingface.co/datasets/{dataset.get('id')}",
                        "license": dataset.get("cardData", {}).get("license", "unknown"),
                        "downloads": dataset.get("downloads", 0),
                        "likes": dataset.get("likes", 0),
                        "n_features": 0,  # Not available from API
                        "quality_score": 0.7
                    }
                    results.append(metadata)
                
                return results

        except Exception as e:
            print(f"HuggingFace search failed: {e}")
            return []

    async def _get_dataset_info(self, dataset_name: str) -> Optional[Dict]:
        """
        Get information about a specific dataset.

        Args:
            dataset_name: Name of the dataset

        Returns:
            Optional[Dict]: Dataset metadata
        """
        try:
            # Load dataset info (without downloading data)
            dataset_info = load_dataset(dataset_name, split="train", streaming=True)
            
            # Get basic info
            features = dataset_info.features if hasattr(dataset_info, 'features') else {}
            
            metadata = {
                "name": dataset_name,
                "title": dataset_name.split("/")[-1],
                "source": "huggingface",
                "uri": f"https://huggingface.co/datasets/{dataset_name}",
                "license": "unknown",  # HF doesn't always provide license info easily
                "features": list(features.keys()) if features else [],
                "n_features": len(features) if features else 0,
            }
            
            return metadata

        except Exception as e:
            print(f"Failed to get HuggingFace dataset info for {dataset_name}: {e}")
            return None

    async def load(
        self,
        dataset_name: str,
        split: str = "train",
        destination: Optional[str] = None
    ) -> Optional[str]:
        """
        Load a HuggingFace dataset and save as parquet.

        Args:
            dataset_name: Name of the dataset
            split: Dataset split to load
            destination: Destination directory

        Returns:
            Optional[str]: Path to saved parquet file
        """
        try:
            # Load dataset
            dataset = load_dataset(dataset_name, split=split)
            
            # Convert to pandas DataFrame
            df = dataset.to_pandas()
            
            # Save to parquet if destination provided
            if destination:
                os.makedirs(destination, exist_ok=True)
                output_path = os.path.join(destination, f"{dataset_name.replace('/', '_')}.parquet")
                df.to_parquet(output_path, index=False)
                return output_path
            
            return None

        except Exception as e:
            print(f"Failed to load HuggingFace dataset {dataset_name}: {e}")
            return None

    async def get_metadata(self, dataset_name: str) -> Optional[Dict]:
        """
        Get detailed metadata for a specific dataset.

        Args:
            dataset_name: Dataset name

        Returns:
            Optional[Dict]: Dataset metadata
        """
        return await self._get_dataset_info(dataset_name)

    async def search_by_task(self, task_type: str, max_results: int = 10) -> List[Dict]:
        """
        Search datasets by ML task type.

        Args:
            task_type: ML task type (classification, regression, etc.)
            max_results: Maximum number of results

        Returns:
            List[Dict]: List of dataset metadata
        """
        # Map task types to common dataset keywords
        task_keywords = {
            "classification": ["classification", "class", "label", "category"],
            "regression": ["regression", "predict", "forecast"],
            "nlp": ["text", "nlp", "language", "sentiment", "translation"],
            "computer_vision": ["image", "vision", "cv", "object", "detection"],
            "time-series": ["time", "series", "temporal", "forecast"],
        }
        
        keywords = task_keywords.get(task_type.lower(), [task_type])
        return await self.search(keywords, task_type, max_results)
