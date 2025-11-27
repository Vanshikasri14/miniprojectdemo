"""Data Collection Agent for finding and downloading datasets."""

import asyncio
import os
import tempfile
from typing import Any, Dict, List, Optional

import pandas as pd

from src.agents.base import BaseAgent
from src.services.huggingface_client import HuggingFaceClient
from src.services.kaggle_client import KaggleClient
from src.services.llm import OllamaLLMService
from src.services.prompts import prompts
from src.services.storage import StorageService
from src.services.uci_client import UCIClient


class DataCollectionAgent(BaseAgent):
    """Agent for searching and collecting datasets from multiple sources."""

    def __init__(
        self,
        llm_service: OllamaLLMService,
        storage: StorageService,
    ) -> None:
        """
        Initialize Data Collection Agent.

        Args:
            llm_service: LLM service instance
            storage: Storage service instance
        """
        super().__init__(llm_service)
        self.storage = storage
        self.kaggle_client = KaggleClient()
        self.hf_client = HuggingFaceClient()
        self.uci_client = UCIClient()

    @property
    def name(self) -> str:
        """Agent name."""
        return "DataCollectionAgent"

    async def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute data collection agent logic.

        Args:
            state: Current workflow state

        Returns:
            Dict: Updated workflow state
        """
        # Check if user provided their own dataset
        user_dataset_uri = state.get("user_dataset_uri")
        
        if user_dataset_uri:
            await self.log(
                state["run_id"],
                "INFO",
                "Using user-provided dataset"
            )
            
            # Load and validate user dataset
            try:
                df = await self.storage.load_dataframe(user_dataset_uri)
                state["dataset_uri"] = user_dataset_uri
                state["metadata"]["dataset_info"] = {
                    "name": "User Provided Dataset",
                    "source": "user_upload",
                    "n_rows": len(df),
                    "n_features": len(df.columns),
                    "columns": list(df.columns),
                }
                
                await self.log(
                    state["run_id"],
                    "INFO",
                    f"User dataset loaded. Rows: {len(df)}, Columns: {len(df.columns)}"
                )
                
                return state
            except Exception as e:
                await self.log(
                    state["run_id"],
                    "ERROR",
                    f"Failed to load user dataset: {str(e)}"
                )
                # Fall through to search for datasets
        
        # If no user dataset, search for datasets
        keywords = state.get("metadata", {}).get("keywords", [])
        task_type = state.get("task_type")
        
        # If no keywords, generate from task type and domain
        if not keywords:
            keywords = []
            if task_type:
                keywords.append(task_type)
            domain = state.get("domain")
            if domain:
                keywords.append(domain)
            if not keywords:
                keywords = ["machine learning", "dataset"]
            
            # Update state with generated keywords
            if "metadata" not in state:
                state["metadata"] = {}
            state["metadata"]["keywords"] = keywords
            
            await self.log(
                state["run_id"],
                "INFO",
                f"Generated keywords for search: {keywords}"
            )

        await self.log(
            state["run_id"],
            "INFO",
            "No user dataset provided. Searching for datasets from Kaggle, HuggingFace, and UCI..."
        )

        # Search datasets from all sources with timeout
        try:
            candidates = await asyncio.wait_for(
                self.search_datasets(keywords, task_type),
                timeout=30  # 30 second timeout for search
            )
        except asyncio.TimeoutError:
            await self.log(
                state["run_id"],
                "WARNING",
                "Dataset search timed out after 30 seconds. Generating synthetic data..."
            )
            state = await self._generate_synthetic_dataset(state)
            return state
        
        # Rank candidates using LLM
        ranked = await self.rank_datasets(candidates, state)
        
        # Store candidates in state
        if "metadata" not in state:
            state["metadata"] = {}
        
        state["metadata"]["dataset_candidates"] = ranked[:5]  # Top 5
        
        await self.log(
            state["run_id"],
            "INFO",
            f"Found {len(ranked)} dataset candidates from multiple sources"
        )
        
        # Auto-select best candidate or wait for user selection
        if ranked and state.get("preferences", {}).get("auto_select_dataset", True):
            selected = ranked[0]
            await self.log(
                state["run_id"],
                "INFO",
                f"Auto-selecting best dataset: {selected['name']} from {selected['source']}"
            )
            state = await self.download_dataset(state, selected)
        elif not ranked:
            # No datasets found - generate synthetic data as fallback
            await self.log(
                state["run_id"],
                "INFO",
                "No datasets found from external sources. Generating synthetic data..."
            )
            state = await self._generate_synthetic_dataset(state)
        else:
            state["status"] = "needs_user_input"
            await self.log(
                state["run_id"],
                "INFO",
                f"Waiting for user to select from {len(ranked)} dataset candidates"
            )
        
        return state

    async def search_datasets(
        self,
        keywords: List[str],
        task_type: Optional[str] = None,
        max_per_source: int = 3  # Reduced from 10 to 3 for faster search
    ) -> List[Dict[str, Any]]:
        """
        Search datasets from all sources in parallel.

        Args:
            keywords: Search keywords
            task_type: ML task type
            max_per_source: Maximum results per source

        Returns:
            List[Dict]: Combined list of dataset candidates
        """
        await self.log(
            "system",
            "INFO",
            f"Searching datasets with keywords: {keywords}"
        )

        # Search all sources in parallel
        results = await asyncio.gather(
            self._search_kaggle(keywords, max_per_source),
            self._search_huggingface(keywords, task_type, max_per_source),
            self._search_uci(keywords, max_per_source),
            return_exceptions=True
        )

        # Combine results
        all_candidates = []
        for result in results:
            if isinstance(result, list):
                all_candidates.extend(result)
            elif isinstance(result, Exception):
                print(f"Search error: {result}")

        await self.log(
            "system",
            "INFO",
            f"Found {len(all_candidates)} total candidates across all sources"
        )

        return all_candidates

    async def _search_kaggle(self, keywords: List[str], max_results: int) -> List[Dict]:
        """Search Kaggle datasets with timeout."""
        try:
            results = await asyncio.wait_for(
                self.kaggle_client.search(keywords, max_results),
                timeout=10  # 10 second timeout
            )
            # Add quality score based on Kaggle metrics
            for result in results:
                result["quality_score"] = self._calculate_kaggle_quality(result)
            return results
        except asyncio.TimeoutError:
            print(f"Kaggle search timed out after 10 seconds")
            return []
        except Exception as e:
            print(f"Kaggle search failed: {e}")
            return []

    async def _search_huggingface(
        self, keywords: List[str], task_type: Optional[str], max_results: int
    ) -> List[Dict]:
        """Search HuggingFace datasets with timeout."""
        try:
            results = await asyncio.wait_for(
                self.hf_client.search(keywords, task_type, max_results),
                timeout=10  # 10 second timeout
            )
            # Add quality score
            for result in results:
                result["quality_score"] = 0.7  # Default score for HF
            return results
        except asyncio.TimeoutError:
            print(f"HuggingFace search timed out after 10 seconds")
            return []
        except Exception as e:
            print(f"HuggingFace search failed: {e}")
            return []

    async def _search_uci(self, keywords: List[str], max_results: int) -> List[Dict]:
        """Search UCI repository with timeout."""
        try:
            results = await asyncio.wait_for(
                self.uci_client.search(keywords, max_results),
                timeout=10  # 10 second timeout
            )
            # Add quality score based on UCI metrics
            for result in results:
                result["quality_score"] = self._calculate_uci_quality(result)
            return results
        except Exception as e:
            print(f"UCI search failed: {e}")
            return []

    def _calculate_kaggle_quality(self, dataset: Dict) -> float:
        """Calculate quality score for Kaggle dataset."""
        score = 0.0
        
        # Usability rating (0-1)
        score += dataset.get("usability_rating", 0.0) * 0.4
        
        # Vote count (normalized)
        votes = min(dataset.get("vote_count", 0) / 100, 1.0)
        score += votes * 0.3
        
        # Download count (normalized)
        downloads = min(dataset.get("download_count", 0) / 1000, 1.0)
        score += downloads * 0.3
        
        return min(score, 1.0)

    def _calculate_uci_quality(self, dataset: Dict) -> float:
        """Calculate quality score for UCI dataset."""
        score = 0.6  # Base score for UCI (well-curated)
        
        # Bonus for larger datasets
        n_instances = dataset.get("n_instances", 0)
        if n_instances > 10000:
            score += 0.2
        elif n_instances > 1000:
            score += 0.1
        
        # Bonus for more features
        n_features = dataset.get("n_features", 0)
        if n_features > 20:
            score += 0.1
        elif n_features > 10:
            score += 0.05
        
        return min(score, 1.0)

    async def rank_datasets(
        self, candidates: List[Dict], state: Dict[str, Any]
    ) -> List[Dict]:
        """
        Rank dataset candidates using LLM.

        Args:
            candidates: List of dataset candidates
            state: Current workflow state

        Returns:
            List[Dict]: Ranked datasets
        """
        if not candidates:
            return []

        # Prepare problem context
        problem_context = {
            "problem_statement": state.get("problem_statement", ""),
            "task_type": state.get("task_type", ""),
            "domain": state.get("domain", ""),
            "keywords": state.get("metadata", {}).get("keywords", []),
        }

        # Generate ranking prompt
        prompt = prompts.dataset_ranking(candidates, problem_context)

        try:
            # Get LLM ranking
            ranking_result = await self.llm.predict_json(prompt)
            ranked_names = [
                item["name"] for item in ranking_result.get("ranked_datasets", [])
            ]

            # Reorder candidates based on LLM ranking
            ranked = []
            for name in ranked_names:
                for candidate in candidates:
                    if candidate["name"] == name:
                        ranked.append(candidate)
                        break

            # Add remaining candidates
            for candidate in candidates:
                if candidate not in ranked:
                    ranked.append(candidate)

            return ranked

        except Exception as e:
            print(f"LLM ranking failed: {e}. Using quality scores.")
            # Fallback to quality score sorting
            return sorted(candidates, key=lambda x: x.get("quality_score", 0), reverse=True)

    async def download_dataset(
        self, state: Dict[str, Any], dataset: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Download selected dataset.

        Args:
            state: Current workflow state
            dataset: Selected dataset metadata

        Returns:
            Dict: Updated state with dataset URI
        """
        source = dataset["source"]
        run_id = state["run_id"]

        await self.log(
            run_id,
            "INFO",
            f"Downloading dataset: {dataset['name']} from {source}"
        )

        try:
            # Create temporary directory for download
            with tempfile.TemporaryDirectory() as temp_dir:
                local_path = None

                # Download based on source
                if source == "kaggle":
                    local_path = await self.kaggle_client.download(
                        dataset["name"], temp_dir
                    )
                elif source == "huggingface":
                    local_path = await self.hf_client.load(
                        dataset["name"], destination=temp_dir
                    )
                elif source == "uci":
                    local_path = await self.uci_client.download(
                        dataset["uri"], temp_dir
                    )

                if not local_path or not os.path.exists(local_path):
                    raise ValueError(f"Failed to download dataset from {source}")

                # Load as DataFrame
                df = self._load_dataframe(local_path)

                # Upload to storage
                dataset_uri = await self.storage.save_dataframe(
                    df, run_id, "raw_dataset.parquet"
                )

                # Update state
                state["dataset_uri"] = dataset_uri
                state["metadata"]["dataset_info"] = {
                    "name": dataset["name"],
                    "source": source,
                    "n_rows": len(df),
                    "n_features": len(df.columns),
                    "columns": list(df.columns),
                }

                await self.log(
                    run_id,
                    "INFO",
                    f"Successfully downloaded dataset. Rows: {len(df)}, Columns: {len(df.columns)}"
                )

                return state

        except Exception as e:
            await self.log(
                run_id,
                "ERROR",
                f"Failed to download dataset: {str(e)}"
            )
            raise

    def _load_dataframe(self, file_path: str) -> pd.DataFrame:
        """Load DataFrame from various file formats."""
        if file_path.endswith('.csv'):
            return pd.read_csv(file_path)
        elif file_path.endswith('.parquet'):
            return pd.read_parquet(file_path)
        elif file_path.endswith('.json'):
            return pd.read_json(file_path)
        elif file_path.endswith(('.xls', '.xlsx')):
            return pd.read_excel(file_path)
        else:
            # Try CSV as default
            return pd.read_csv(file_path)
    
    async def _generate_synthetic_dataset(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Generate synthetic dataset when no external data is available."""
        from src.services.synthetic_data import generate_synthetic_data
        import numpy as np
        
        run_id = state["run_id"]
        task_type = state.get("task_type", "classification")
        
        await self.log(
            run_id,
            "INFO",
            f"Generating synthetic {task_type} dataset..."
        )
        
        # Generate synthetic data based on task type
        n_samples = 1000
        n_features = 10
        
        try:
            df = generate_synthetic_data(task_type, n_samples, n_features)
            
            # Upload to storage
            dataset_uri = await self.storage.save_dataframe(
                df, run_id, "synthetic_dataset.parquet"
            )
            
            # Update state
            state["dataset_uri"] = dataset_uri
            state["metadata"]["dataset_info"] = {
                "name": f"Synthetic {task_type.title()} Dataset",
                "source": "synthetic",
                "n_rows": len(df),
                "n_features": len(df.columns),
                "columns": list(df.columns),
            }
            
            await self.log(
                run_id,
                "INFO",
                f"Generated synthetic dataset: {n_samples} rows × {n_features} features"
            )
            
            return state
            
        except Exception as e:
            await self.log(
                run_id,
                "ERROR",
                f"Failed to generate synthetic data: {str(e)}"
            )
            raise


    async def prepare_approval_data(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Prepare data for user approval after data collection.

        Args:
            state: Current workflow state

        Returns:
            Dict with approval data
        """
        from src.models.schemas import ApprovalOption

        # Check if synthetic data was generated
        dataset_uri = state.get("dataset_uri")
        dataset_info = state.get("metadata", {}).get("dataset_info", {})
        
        # Load dataset preview
        preview_data = None
        statistics = None
        
        if dataset_uri:
            try:
                df = await self.storage.load_dataframe(dataset_uri)
                
                # Create preview (first 10 rows)
                preview_data = {
                    "columns": list(df.columns),
                    "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
                    "sample_rows": df.head(10).to_dict(orient="records"),
                    "total_rows": len(df),
                    "total_columns": len(df.columns)
                }
                
                # Calculate statistics
                statistics = {
                    "shape": {"rows": len(df), "columns": len(df.columns)},
                    "missing_values": df.isnull().sum().to_dict(),
                    "numeric_columns": list(df.select_dtypes(include=['number']).columns),
                    "categorical_columns": list(df.select_dtypes(include=['object', 'category']).columns),
                }
                
                # Add basic stats for numeric columns
                if statistics["numeric_columns"]:
                    numeric_stats = df[statistics["numeric_columns"]].describe().to_dict()
                    statistics["numeric_summary"] = numeric_stats
                    
            except Exception as e:
                await self.log(
                    state["run_id"],
                    "ERROR",
                    f"Failed to load dataset for approval: {str(e)}"
                )
        
        # Prepare approval options
        options = [
            ApprovalOption(
                label="Accept Data",
                value="approve",
                description="Use this dataset for training",
                is_default=True
            ),
            ApprovalOption(
                label="Regenerate",
                value="reject",
                description="Generate new synthetic data with different parameters"
            ),
            ApprovalOption(
                label="Upload My Own",
                value="skip",
                description="Skip and upload your own dataset"
            )
        ]
        
        return {
            "type": "data_review",
            "data": {
                "dataset_info": dataset_info,
                "preview": preview_data,
                "statistics": statistics,
                "source": dataset_info.get("source", "unknown"),
                "is_synthetic": dataset_info.get("source") == "synthetic"
            },
            "options": options
        }

    async def apply_user_modifications(
        self,
        state: Dict[str, Any],
        modifications: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Apply user modifications to data generation parameters.

        Args:
            state: Current workflow state
            modifications: User modifications

        Returns:
            Updated state
        """
        # Apply modifications to synthetic data generation parameters
        if "synthetic_data_params" in modifications:
            if "metadata" not in state:
                state["metadata"] = {}
            state["metadata"]["synthetic_data_params"] = modifications["synthetic_data_params"]
            
            await self.log(
                state["run_id"],
                "INFO",
                "Applying user modifications to synthetic data parameters"
            )
        
        # If user wants to upload their own dataset
        if "user_dataset_uri" in modifications:
            state["user_dataset_uri"] = modifications["user_dataset_uri"]
            
            await self.log(
                state["run_id"],
                "INFO",
                "User provided custom dataset URI"
            )
        
        # Update any other parameters
        for key, value in modifications.items():
            if key not in ["synthetic_data_params", "user_dataset_uri"]:
                state[key] = value
        
        return state
