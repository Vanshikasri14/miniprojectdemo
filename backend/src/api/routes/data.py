"""API routes for data operations."""

import os
import tempfile
from typing import List
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
import pandas as pd

from src.agents.data_collection import DataCollectionAgent
from src.api.dependencies import get_db, get_storage_service
from src.models.schemas import (
    DatasetSearchRequest,
    DatasetSearchResponse,
    DatasetCandidate,
    SyntheticDataRequest,
    SyntheticDataResponse,
)
from src.services.llm import llm_service
from src.services.storage import StorageService
from src.services.synthetic_data import SyntheticDataGenerator

router = APIRouter(prefix="/data", tags=["Data"])


def get_data_collection_agent(
    storage: StorageService = Depends(get_storage_service),
) -> DataCollectionAgent:
    """Get Data Collection Agent dependency."""
    return DataCollectionAgent(llm_service, storage)


@router.post("/search", response_model=DatasetSearchResponse)
async def search_datasets(
    request: DatasetSearchRequest,
    agent: DataCollectionAgent = Depends(get_data_collection_agent),
    db: AsyncSession = Depends(get_db),
) -> DatasetSearchResponse:
    """
    Search for datasets across Kaggle, HuggingFace, and UCI.

    Args:
        request: Dataset search request
        agent: Data Collection Agent instance
        db: Database session

    Returns:
        DatasetSearchResponse: Search results with ranked candidates
    """
    try:
        # Search datasets
        candidates = await agent.search_datasets(
            keywords=request.keywords,
            task_type=None,
            max_per_source=10
        )

        # Filter by license
        if request.license_allowlist:
            candidates = [
                c for c in candidates
                if c.get("license", "unknown").lower() in [l.lower() for l in request.license_allowlist]
            ]

        # Filter by minimum rows (if available)
        candidates = [
            c for c in candidates
            if c.get("n_instances", 0) >= request.min_rows or c.get("est_rows", 0) >= request.min_rows
        ]

        # Convert to response format
        dataset_candidates = []
        for c in candidates[:10]:  # Top 10
            dataset_candidates.append(
                DatasetCandidate(
                    name=c.get("name", ""),
                    source=c.get("source", ""),
                    uri=c.get("uri", ""),
                    license=c.get("license", "unknown"),
                    est_rows=c.get("n_instances", c.get("est_rows", 0)),
                    n_features=c.get("n_features", 0),
                    quality_score=c.get("quality_score", 0.0),
                    schema=c.get("schema", {})
                )
            )

        return DatasetSearchResponse(
            candidates=dataset_candidates,
            selected=dataset_candidates[0] if dataset_candidates else None
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Dataset search failed: {str(e)}")


@router.post("/download")
async def download_dataset(
    dataset_name: str,
    source: str,
    run_id: str,
    agent: DataCollectionAgent = Depends(get_data_collection_agent),
    db: AsyncSession = Depends(get_db),
):
    """
    Download a specific dataset.

    Args:
        dataset_name: Name of the dataset
        source: Source (kaggle, huggingface, uci)
        run_id: Run identifier
        agent: Data Collection Agent instance
        db: Database session

    Returns:
        Dict: Download result with dataset URI
    """
    try:
        # Create dataset metadata
        dataset = {
            "name": dataset_name,
            "source": source,
            "uri": f"https://{source}.com/datasets/{dataset_name}"  # Simplified
        }

        # Create state
        state = {
            "run_id": run_id,
            "metadata": {}
        }

        # Download dataset
        updated_state = await agent.download_dataset(state, dataset)

        return {
            "status": "success",
            "dataset_uri": updated_state.get("dataset_uri"),
            "dataset_info": updated_state.get("metadata", {}).get("dataset_info", {})
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Dataset download failed: {str(e)}")


@router.post("/synthetic", response_model=SyntheticDataResponse)
async def generate_synthetic_data(
    request: SyntheticDataRequest,
    storage: StorageService = Depends(get_storage_service),
    db: AsyncSession = Depends(get_db),
) -> SyntheticDataResponse:
    """
    Generate synthetic data based on schema hint.

    Args:
        request: Synthetic data generation request
        storage: Storage service
        db: Database session

    Returns:
        SyntheticDataResponse: Generated data information
    """
    try:
        generator = SyntheticDataGenerator()

        # Generate synthetic data
        n_rows = request.schema_hint.get("rows", 10000)
        synthetic_df = await generator.generate(
            schema_hint=request.schema_hint,
            n_rows=n_rows,
            method=request.method
        )

        # Save to storage
        dataset_uri = await storage.save_dataframe(
            synthetic_df,
            str(request.run_id),
            "synthetic_dataset.parquet"
        )

        # Generate profile (simple summary)
        profile_text = f"""# Synthetic Data Profile

**Rows:** {len(synthetic_df)}
**Columns:** {len(synthetic_df.columns)}

## Columns
{synthetic_df.dtypes.to_string()}

## Summary Statistics
{synthetic_df.describe().to_string()}
"""

        profile_uri = await storage.save_text(
            profile_text,
            str(request.run_id),
            "synthetic_profile.txt"
        )

        return SyntheticDataResponse(
            dataset_uri=dataset_uri,
            profile_uri=profile_uri,
            notes=f"Generated {len(synthetic_df)} rows with {len(synthetic_df.columns)} columns using {request.method}"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Synthetic data generation failed: {str(e)}")


@router.post("/upload")
async def upload_dataset(
    file: UploadFile = File(...),
    run_id: str = None,
    storage: StorageService = Depends(get_storage_service),
    db: AsyncSession = Depends(get_db),
):
    """
    Upload a user's own dataset.

    Args:
        file: Uploaded file (CSV, Excel, Parquet, JSON)
        run_id: Run identifier (optional, will generate if not provided)
        storage: Storage service
        db: Database session

    Returns:
        Dict: Upload result with dataset URI
    """
    try:
        # Generate run_id if not provided
        if not run_id:
            run_id = str(uuid4())
        
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        try:
            # Load dataframe based on file type
            if file.filename.endswith('.csv'):
                df = pd.read_csv(tmp_file_path)
            elif file.filename.endswith('.parquet'):
                df = pd.read_parquet(tmp_file_path)
            elif file.filename.endswith('.json'):
                df = pd.read_json(tmp_file_path)
            elif file.filename.endswith(('.xls', '.xlsx')):
                df = pd.read_excel(tmp_file_path)
            else:
                raise HTTPException(status_code=400, detail="Unsupported file format. Use CSV, Excel, Parquet, or JSON")
            
            # Validate dataset
            if len(df) == 0:
                raise HTTPException(status_code=400, detail="Dataset is empty")
            
            # Save to storage
            dataset_uri = await storage.save_dataframe(
                df,
                run_id,
                f"user_dataset_{file.filename}"
            )
            
            return {
                "status": "success",
                "dataset_uri": dataset_uri,
                "run_id": run_id,
                "dataset_info": {
                    "filename": file.filename,
                    "n_rows": len(df),
                    "n_features": len(df.columns),
                    "columns": list(df.columns),
                    "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()}
                }
            }
        
        finally:
            # Clean up temporary file
            if os.path.exists(tmp_file_path):
                os.unlink(tmp_file_path)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Dataset upload failed: {str(e)}")
