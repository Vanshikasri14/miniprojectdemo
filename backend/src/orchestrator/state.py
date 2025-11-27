"""Workflow state management for LangGraph orchestrator."""

import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional, TypedDict


class WorkflowState(TypedDict, total=False):
    """State model for ML workflow orchestration."""
    
    # Core identifiers
    run_id: str
    user_id: str
    status: str  # in_progress, completed, failed, needs_user_input
    current_agent: str
    
    # Problem definition
    mode: str  # ps_provided, ps_generate
    problem_statement: Optional[str]
    task_type: Optional[str]
    domain: Optional[str]
    goal: Optional[str]
    
    # Data
    dataset_uri: Optional[str]
    user_dataset_uri: Optional[str]
    train_uri: Optional[str]
    test_uri: Optional[str]
    
    # Model
    model_uri: Optional[str]
    
    # Results
    evaluation: Optional[Dict[str, Any]]
    deployment: Optional[Dict[str, Any]]
    
    # Configuration
    preferences: Dict[str, Any]
    
    # Metadata and artifacts
    metadata: Dict[str, Any]
    artifacts: Dict[str, str]
    errors: List[str]
    
    # Timestamps
    created_at: Optional[str]
    updated_at: Optional[str]
    completed_at: Optional[str]


def create_initial_state(
    user_id: str,
    mode: str,
    problem_statement: Optional[str] = None,
    domain: Optional[str] = None,
    goal: Optional[str] = None,
    preferences: Optional[Dict[str, Any]] = None,
    user_dataset_uri: Optional[str] = None,
    automation_level: str = "FULL_AUTO"
) -> WorkflowState:
    """
    Create initial workflow state.
    
    Args:
        user_id: User identifier
        mode: Workflow mode (ps_provided or ps_generate)
        problem_statement: Problem statement (if mode is ps_provided)
        domain: Domain (if mode is ps_generate)
        goal: Goal (if mode is ps_generate)
        preferences: User preferences
        user_dataset_uri: URI of user-provided dataset (optional)
        automation_level: Automation level (FULL_MANUAL, SEMI_AUTO, FULL_AUTO)
    
    Returns:
        WorkflowState: Initial state
    """
    now = datetime.utcnow().isoformat()
    
    # Add automation level to preferences
    prefs = preferences or {}
    prefs["automation_level"] = automation_level
    
    state: WorkflowState = {
        "run_id": str(uuid.uuid4()),
        "user_id": user_id,
        "status": "in_progress",
        "current_agent": "ProblemStatementAgent",
        "mode": mode,
        "problem_statement": problem_statement,
        "domain": domain,
        "goal": goal,
        "user_dataset_uri": user_dataset_uri,
        "preferences": prefs,
        "metadata": {},
        "artifacts": {},
        "errors": [],
        "created_at": now,
        "updated_at": now,
    }
    
    return state


def update_state(
    state: WorkflowState,
    updates: Dict[str, Any]
) -> WorkflowState:
    """
    Update workflow state.
    
    Args:
        state: Current state
        updates: Updates to apply
    
    Returns:
        WorkflowState: Updated state
    """
    state.update(updates)
    state["updated_at"] = datetime.utcnow().isoformat()
    return state


def mark_completed(state: WorkflowState) -> WorkflowState:
    """Mark workflow as completed."""
    state["status"] = "completed"
    state["completed_at"] = datetime.utcnow().isoformat()
    return state


def mark_failed(state: WorkflowState, error: str) -> WorkflowState:
    """Mark workflow as failed."""
    state["status"] = "failed"
    state["errors"].append(error)
    state["completed_at"] = datetime.utcnow().isoformat()
    return state


def needs_user_input(state: WorkflowState) -> WorkflowState:
    """Mark workflow as needing user input."""
    state["status"] = "needs_user_input"
    return state



async def save_workflow_state(state: WorkflowState):
    """
    Save workflow state to database for pause/resume.

    Args:
        state: Current workflow state
    """
    from sqlalchemy import update
    from src.models.database import Run
    from src.models.connection import get_async_db
    from uuid import UUID

    async for db in get_async_db():
        try:
            stmt = (
                update(Run)
                .where(Run.run_id == UUID(state["run_id"]))
                .values(
                    status=state["status"],
                    current_agent=state.get("current_agent"),
                    run_metadata=state.get("metadata", {})
                )
            )
            await db.execute(stmt)
            await db.commit()
        finally:
            await db.close()
        break


async def resume_workflow(run_id: str) -> Optional[WorkflowState]:
    """
    Resume a paused workflow.

    Args:
        run_id: Run identifier

    Returns:
        WorkflowState: Restored state or None
    """
    from sqlalchemy import select
    from src.models.database import Run
    from src.models.connection import get_async_db
    from uuid import UUID

    async for db in get_async_db():
        try:
            result = await db.execute(
                select(Run).where(Run.run_id == UUID(run_id))
            )
            run = result.scalar_one_or_none()

            if not run:
                return None

            # Reconstruct state from database
            state: WorkflowState = {
                "run_id": str(run.run_id),
                "user_id": run.user_id,
                "status": run.status,
                "current_agent": run.current_agent,
                "problem_statement": run.problem_statement,
                "task_type": run.task_type,
                "domain": run.domain,
                "preferences": run.preferences or {},
                "metadata": run.run_metadata or {},
                "artifacts": {},
                "errors": [],
                "created_at": run.created_at.isoformat() if run.created_at else None,
                "updated_at": run.updated_at.isoformat() if run.updated_at else None,
            }

            return state

        finally:
            await db.close()
        break

    return None
