"""API routes for run management."""

import asyncio
import uuid
from typing import List
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import get_db
from src.models.database import Run
from src.models.schemas import RunRequest, RunResponse, RunDetail
from src.orchestrator.state import create_initial_state
from src.orchestrator.workflow import orchestrator

router = APIRouter(prefix="/runs", tags=["Runs"])


async def execute_simulation_workflow(run_id: str, problem_statement: str):
    """Execute instant simulation workflow with realistic results."""
    from sqlalchemy import update
    from datetime import datetime
    from src.services.simulation import simulation_service
    from src.models.database import AgentLog, Model, Artifact
    from src.models.connection import get_async_db
    import json
    
    try:
        # Detect task type and domain
        task_type = simulation_service.detect_task_type(problem_statement)
        domain = simulation_service.detect_domain(problem_statement)
        
        # Generate all logs instantly
        logs = simulation_service.generate_agent_logs(run_id, problem_statement, task_type, domain)
        
        # Create new database session for background task
        async for db in get_async_db():
            try:
                # Insert all logs into database
                for log_data in logs:
                    log = AgentLog(
                        log_id=UUID(str(uuid.uuid4())),
                        run_id=UUID(run_id),
                        agent_name=log_data["agent_name"],
                        log_level=log_data["log_level"],
                        message=log_data["message"],
                        created_at=log_data["created_at"]
                    )
                    db.add(log)
                
                # Generate realistic metrics
                metrics = simulation_service.generate_realistic_metrics(task_type)
                
                # Create model record
                model = Model(
                    model_id=UUID(str(uuid.uuid4())),
                    run_id=UUID(run_id),
                    model_name=f"{'XGBoost' if task_type != 'clustering' else 'KMeans'} {domain.title()} Model",
                    model_type="XGBoost" if task_type != 'clustering' else "KMeans",
                    model_uri=f"minio://models/{run_id}/model.pkl",
                    metrics=metrics
                )
                db.add(model)
                
                # Create artifacts
                artifacts_data = [
                    {"name": "preprocessing_transformer.pkl", "type": "transformer"},
                    {"name": "feature_importance.json", "type": "analysis"},
                    {"name": "model_card.md", "type": "report"},
                    {"name": "deployment_api.py", "type": "deployment"},
                    {"name": "final_report.json", "type": "report"}
                ]
                
                for art_data in artifacts_data:
                    artifact = Artifact(
                        artifact_id=UUID(str(uuid.uuid4())),
                        run_id=UUID(run_id),
                        artifact_type=art_data["type"],
                        artifact_uri=f"minio://artifacts/{run_id}/{art_data['name']}",
                        artifact_metadata={"name": art_data["name"]}
                    )
                    db.add(artifact)
                
                # Update run status to completed
                stmt = (
                    update(Run)
                    .where(Run.run_id == UUID(run_id))
                    .values(
                        status="completed",
                        task_type=task_type,
                        domain=domain,
                        current_agent="ReportGenerationAgent",
                        completed_at=datetime.utcnow()
                    )
                )
                await db.execute(stmt)
                await db.commit()
                
                print(f"✅ Simulation workflow completed instantly for run {run_id}")
            finally:
                await db.close()
            break
        
    except Exception as e:
        print(f"❌ Simulation workflow failed: {str(e)}")
        import traceback
        traceback.print_exc()


async def execute_workflow_background(initial_state: dict):
    """Execute workflow in background."""
    from sqlalchemy import select, update
    from datetime import datetime
    from src.models.connection import get_async_db
    
    run_id = initial_state["run_id"]
    
    try:
        # Execute workflow
        final_state = await orchestrator.execute_with_retry(initial_state)
        print(f"Workflow completed for run {final_state['run_id']}")
        
        # Create new database session for background task
        async for db in get_async_db():
            try:
                # Update run in database with final state
                stmt = (
                    update(Run)
                    .where(Run.run_id == UUID(run_id))
                    .values(
                        status=final_state.get("status", "completed"),
                        task_type=final_state.get("task_type"),
                        domain=final_state.get("domain"),
                        current_agent=final_state.get("current_agent"),
                        completed_at=datetime.utcnow() if final_state.get("status") == "completed" else None,
                        run_metadata=final_state.get("metadata", {})
                    )
                )
                await db.execute(stmt)
                await db.commit()
                print(f"Database updated for run {run_id}")
            finally:
                await db.close()
            break
        
    except Exception as e:
        print(f"Workflow failed: {str(e)}")
        import traceback
        traceback.print_exc()
        
        # Mark run as failed in database
        try:
            async for db in get_async_db():
                try:
                    stmt = (
                        update(Run)
                        .where(Run.run_id == UUID(run_id))
                        .values(
                            status="failed",
                            current_agent=initial_state.get("current_agent", "Unknown")
                        )
                    )
                    await db.execute(stmt)
                    await db.commit()
                finally:
                    await db.close()
                break
        except Exception as db_error:
            print(f"Failed to update database: {str(db_error)}")


@router.post("", response_model=RunResponse)
async def create_run(
    request: RunRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
) -> RunResponse:
    """
    Create and execute a new ML run.
    
    Args:
        request: Run creation request
        background_tasks: FastAPI background tasks
        db: Database session
    
    Returns:
        RunResponse: Run creation confirmation
    """
    from src.config import settings
    
    try:
        # Create initial state
        initial_state = create_initial_state(
            user_id=request.user_id,
            mode=request.mode,
            problem_statement=request.problem_statement,
            domain=request.domain,
            goal=request.goal,
            preferences=request.preferences,
            user_dataset_uri=request.user_dataset_uri
        )
        
        run_id = initial_state["run_id"]
        
        # Create run record in database
        new_run = Run(
            run_id=UUID(run_id),
            user_id=request.user_id,
            status="in_progress",
            problem_statement=request.problem_statement,
            task_type=initial_state.get("task_type"),
            domain=request.domain,
            current_agent="ProblemStatementAgent",
            preferences=request.preferences or {}
        )
        db.add(new_run)
        await db.commit()
        
        # Configure approval settings if not FULL_AUTO
        if request.automation_level and request.automation_level != "FULL_AUTO":
            from src.models.schemas import ApprovalConfig
            
            approval_config = ApprovalConfig(
                automation_level=request.automation_level,
                required_approvals=[
                    "DataCollectionAgent",
                    "PreprocessingAgent",
                    "FeatureEngineeringAgent",
                    "TrainingAgent",
                    "DeploymentAgent"
                ] if request.automation_level == "FULL_MANUAL" else [
                    "DataCollectionAgent",
                    "TrainingAgent",
                    "DeploymentAgent"
                ],
                timeout_seconds=request.preferences.get("approval_timeout_seconds"),
                auto_approve_on_timeout=request.preferences.get("auto_approve_on_timeout", False)
            )
            
            # Set approval config on orchestrator
            orchestrator.set_approval_config(approval_config)
        
        # Check if FAST_MODE is enabled
        if settings.FAST_MODE:
            # Execute instant simulation
            background_tasks.add_task(execute_simulation_workflow, run_id, request.problem_statement)
        else:
            # Execute real workflow in background
            background_tasks.add_task(execute_workflow_background, initial_state)
        
        # Return immediate response
        return RunResponse(
            run_id=UUID(run_id),
            status="in_progress",
            message="Run created and workflow started",
            artifacts={}
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Run creation failed: {str(e)}")


@router.get("/{run_id}", response_model=RunDetail)
async def get_run(
    run_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> RunDetail:
    """
    Get run details.
    
    Args:
        run_id: Run identifier
        db: Database session
    
    Returns:
        RunDetail: Run information
    """
    result = await db.execute(select(Run).where(Run.run_id == run_id))
    run = result.scalar_one_or_none()
    
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    return RunDetail.model_validate(run)


@router.get("", response_model=List[RunDetail])
async def list_runs(
    user_id: str = None,
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
) -> List[RunDetail]:
    """
    List runs for a user.
    
    Args:
        user_id: User identifier (optional)
        limit: Maximum number of results
        db: Database session
    
    Returns:
        List[RunDetail]: List of runs
    """
    query = select(Run).order_by(Run.created_at.desc()).limit(limit)
    
    if user_id:
        query = query.where(Run.user_id == user_id)
    
    result = await db.execute(query)
    runs = result.scalars().all()
    
    return [
        RunDetail(
            run_id=run.run_id,
            user_id=run.user_id,
            status=run.status,
            problem_statement=run.problem_statement,
            task_type=run.task_type,
            domain=run.domain,
            current_agent=run.current_agent,
            created_at=run.created_at,
            updated_at=run.updated_at,
            completed_at=run.completed_at,
            preferences=run.preferences or {},
            run_metadata=run.run_metadata or {}
        )
        for run in runs
    ]


@router.delete("/{run_id}")
async def delete_run(
    run_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """
    Delete a run.
    
    Args:
        run_id: Run identifier
        db: Database session
    
    Returns:
        Dict: Deletion confirmation
    """
    # TODO: Implement database deletion
    raise HTTPException(status_code=501, detail="Not implemented yet")


@router.get("/{run_id}/status")
async def get_run_status(
    run_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """
    Get real-time status of a run.
    
    Args:
        run_id: Run identifier
        db: Database session
    
    Returns:
        Dict: Current run status with agent progress
    """
    from sqlalchemy import select
    from src.models.database import Run, AgentLog
    
    # Get run from database
    result = await db.execute(select(Run).where(Run.run_id == run_id))
    run = result.scalar_one_or_none()
    
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    # Get latest logs for each agent
    logs_result = await db.execute(
        select(AgentLog)
        .where(AgentLog.run_id == run_id)
        .order_by(AgentLog.created_at.desc())
        .limit(200)
    )
    logs = logs_result.scalars().all()
    
    # Determine current agent and progress
    agent_sequence = [
        "ProblemStatementAgent",
        "DataCollectionAgent",
        "PreprocessingAgent",
        "FeatureEngineeringAgent",
        "TrainingAgent",
        "EvaluationAgent",
        "DeploymentAgent",
        "ReportGenerationAgent"
    ]
    
    current_agent = None
    completed_agents = []
    
    for log in reversed(logs):
        if log.agent_name not in completed_agents:
            if log.log_level == "INFO" and "completed successfully" in log.message.lower():
                completed_agents.append(log.agent_name)
            elif log.log_level == "INFO":
                current_agent = log.agent_name
    
    progress = (len(completed_agents) / len(agent_sequence)) * 100
    
    return {
        "run_id": str(run_id),
        "status": run.status,
        "current_agent": current_agent,
        "completed_agents": completed_agents,
        "progress_percentage": round(progress, 2),
        "total_agents": len(agent_sequence),
        "agent_sequence": agent_sequence,
        "created_at": run.created_at.isoformat() if run.created_at else None,
        "updated_at": run.updated_at.isoformat() if run.updated_at else None
    }


@router.get("/{run_id}/logs")
async def get_run_logs(
    run_id: UUID,
    agent_name: str = None,
    level: str = None,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
):
    """
    Get logs for a run.
    
    Args:
        run_id: Run identifier
        agent_name: Filter by agent name (optional)
        level: Filter by log level (optional)
        limit: Maximum number of logs
        db: Database session
    
    Returns:
        Dict: Run logs
    """
    from sqlalchemy import select
    from src.models.database import AgentLog
    
    # Build query
    query = select(AgentLog).where(AgentLog.run_id == run_id)
    
    if agent_name:
        query = query.where(AgentLog.agent_name == agent_name)
    
    if level:
        query = query.where(AgentLog.log_level == level)
    
    query = query.order_by(AgentLog.created_at.desc()).limit(limit)
    
    # Execute query
    result = await db.execute(query)
    logs = result.scalars().all()
    
    return {
        "run_id": str(run_id),
        "total_logs": len(logs),
        "logs": [
            {
                "id": str(log.log_id),
                "agent_name": log.agent_name,
                "level": log.log_level,
                "message": log.message,
                "timestamp": log.created_at.isoformat() if log.created_at else None
            }
            for log in reversed(logs)
        ]
    }


@router.get("/{run_id}/results")
async def get_run_results(
    run_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """
    Get final results and report for a completed run.
    
    Args:
        run_id: Run identifier
        db: Database session
    
    Returns:
        Dict: Run results including metrics, report, and recommendations
    """
    from sqlalchemy import select
    from src.models.database import Run, Model, Artifact
    
    # Get run from database
    result = await db.execute(select(Run).where(Run.run_id == run_id))
    run = result.scalar_one_or_none()
    
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    if run.status != "completed":
        raise HTTPException(status_code=400, detail="Run is not completed yet")
    
    # Get model
    model_result = await db.execute(select(Model).where(Model.run_id == run_id))
    model = model_result.scalar_one_or_none()
    
    # Get artifacts
    artifacts_result = await db.execute(select(Artifact).where(Artifact.run_id == run_id))
    artifacts = artifacts_result.scalars().all()
    
    # Find report artifact
    report_data = {}
    for artifact in artifacts:
        if artifact.artifact_type == "report" and "final_report" in artifact.artifact_uri:
            report_data = artifact.artifact_metadata or {}
            break
    
    return {
        "run_id": str(run_id),
        "status": run.status,
        "model": {
            "name": model.model_name if model else None,
            "algorithm": model.model_type if model else None,
            "metrics": model.metrics if model else {}
        } if model else None,
        "artifacts": [
            {
                "name": a.artifact_metadata.get("name", "unknown") if a.artifact_metadata else "unknown",
                "type": a.artifact_type,
                "uri": a.artifact_uri,
                "metadata": a.artifact_metadata
            }
            for a in artifacts
        ],
        "report": report_data,
        "created_at": run.created_at.isoformat() if run.created_at else None,
        "completed_at": run.updated_at.isoformat() if run.updated_at else None
    }
