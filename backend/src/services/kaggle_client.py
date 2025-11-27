"""Kaggle API client for dataset search and download."""

import os
import tempfile
from typing import Dict, List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from kaggle.api.kaggle_api_extended import KaggleApi

from src.config import settings


class KaggleClient:
    """Client for interacting with Kaggle API."""

    def __init__(self) -> None:
        """Initialize Kaggle API client."""
        self.api = None
        self.authenticated = False
        
    def _ensure_authenticated(self) -> None:
        """Lazy initialization and authentication of Kaggle API."""
        if self.api is not None:
            return
            
        try:
            from kaggle.api.kaggle_api_extended import KaggleApi
            
            # Set credentials from environment before creating API instance
            if settings.KAGGLE_USERNAME and settings.KAGGLE_KEY:
                os.environ["KAGGLE_USERNAME"] = settings.KAGGLE_USERNAME
                os.environ["KAGGLE_KEY"] = settings.KAGGLE_KEY
            
            self.api = KaggleApi()
            self.api.authenticate()
            self.authenticated = True
        except Exception as e:
            print(f"Kaggle authentication failed: {e}")
            self.authenticated = False
            raise Exception(f"Kaggle API not available: {e}")

    async def search(self, keywords: List[str], max_results: int = 10) -> List[Dict]:
        """
        Search for datasets on Kaggle.

        Args:
            keywords: List of search keywords
            max_results: Maximum number of results to return

        Returns:
            List[Dict]: List of dataset metadata
        """
        try:
            self._ensure_authenticated()
        except Exception:
            print("Kaggle API not authenticated. Skipping search.")
            return []

        try:
            # Join keywords for search query
            query = " ".join(keywords)
            
            # Search datasets
            datasets = self.api.dataset_list(search=query, page_size=max_results)
            
            # Parse results
            results = []
            for dataset in datasets:
                metadata = {
                    "name": dataset.ref,
                    "title": dataset.title,
                    "source": "kaggle",
                    "uri": f"https://www.kaggle.com/datasets/{dataset.ref}",
                    "license": getattr(dataset, "licenseName", "unknown"),
                    "size_bytes": getattr(dataset, "totalBytes", 0),
                    "download_count": getattr(dataset, "downloadCount", 0),
                    "vote_count": getattr(dataset, "voteCount", 0),
                    "usability_rating": getattr(dataset, "usabilityRating", 0.0),
                    "description": getattr(dataset, "subtitle", ""),
                }
                results.append(metadata)
            
            return results

        except Exception as e:
            print(f"Kaggle search failed: {e}")
            return []

    async def download(self, dataset_ref: str, destination: str) -> Optional[str]:
        """
        Download a Kaggle dataset.

        Args:
            dataset_ref: Dataset reference (e.g., "username/dataset-name")
            destination: Destination directory

        Returns:
            Optional[str]: Path to downloaded file, or None if failed
        """
        self._ensure_authenticated()

        try:
            # Create destination directory
            os.makedirs(destination, exist_ok=True)
            
            # Download dataset
            self.api.dataset_download_files(
                dataset_ref,
                path=destination,
                unzip=True
            )
            
            # Find the downloaded file (usually CSV or parquet)
            for file in os.listdir(destination):
                if file.endswith(('.csv', '.parquet', '.json')):
                    return os.path.join(destination, file)
            
            # Return first file if no common format found
            files = os.listdir(destination)
            if files:
                return os.path.join(destination, files[0])
            
            return None

        except Exception as e:
            print(f"Kaggle download failed: {e}")
            return None

    async def get_metadata(self, dataset_ref: str) -> Optional[Dict]:
        """
        Get detailed metadata for a specific dataset.

        Args:
            dataset_ref: Dataset reference

        Returns:
            Optional[Dict]: Dataset metadata
        """
        try:
            self._ensure_authenticated()
        except Exception:
            return None

        try:
            dataset = self.api.dataset_view(dataset_ref)
            
            metadata = {
                "name": dataset.ref,
                "title": dataset.title,
                "source": "kaggle",
                "uri": f"https://www.kaggle.com/datasets/{dataset.ref}",
                "license": getattr(dataset, "licenseName", "unknown"),
                "size_bytes": getattr(dataset, "totalBytes", 0),
                "download_count": getattr(dataset, "downloadCount", 0),
                "vote_count": getattr(dataset, "voteCount", 0),
                "usability_rating": getattr(dataset, "usabilityRating", 0.0),
                "description": getattr(dataset, "subtitle", ""),
                "creator": getattr(dataset, "creatorName", ""),
                "last_updated": str(getattr(dataset, "lastUpdated", "")),
            }
            
            return metadata

        except Exception as e:
            print(f"Failed to get Kaggle metadata: {e}")
            return None

    def is_authenticated(self) -> bool:
        """Check if Kaggle API is authenticated."""
        try:
            self._ensure_authenticated()
            return self.authenticated
        except Exception:
            return False
