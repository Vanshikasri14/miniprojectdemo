"""Enhanced workflow orchestrator with approval support."""

import asyncio
from typing import Any, Dict, Optional
from uuid import UUID

from src.agents.base import BaseAgent
from src.orchestrator.state import WorkflowState
from src.services.approval_manager import approval_manager
from src.models.schemas import ApprovalConfig, ApprovalOption
from src.models.connection import get_async_db


class ApprovalIntegration:
    """Mixin for approval integration in workflow orchestrator."""

    def __init__(self):
        """Initialize approval integration."""
        self.approval_config: Optional[ApprovalConfig] = None

    def set_approval_config(self, config: ApprovalConfig):
        """Set approval configuration for workflow."""
        self.approval_config = config

    def _requires_approval(self, agent_name: str) -> bool:
        """
        Check if agent requires approval based on configuration.

        Args:
            agent_name: Name of the agent

        Returns:
            bool: True if approval required
        """
        if not self.approval_config:
            return False

        # FULL_AUTO mode: no approvals
        if self.approval_config.automation_level == "FULL_AUTO":
            return False

        # FULL_MANUAL mode: all agents require approval
        if self.approval_config.automation_level == "FULL_MANUAL":
            return True

        # SEMI_AUTO mode: only specified agents require approval
        if self.approval_config.automation_level == "SEMI_AUTO":
            return agent_name in self.approval_config.required_approvals

        return False

    async def _execute_agent_with_approval(
        self,
        agent: BaseAgent,
        state: WorkflowState,
        agent_name: str
    ) -> WorkflowState:
        """
        Execute agent with approval integration.

        Args:
            agent: Agent instance to execute
            state: Current workflow state
            agent_name: Name of the agent

        Returns:
            WorkflowState: Updated state
        """
        # Execute agent
        result_state = await agent.execute(state)

        # Check if approval required
        if not self._requires_approval(agent_name):
            return result_state

        # Get approval data from agent
        approval_data = await self._get_approval_data(agent, result_state)
        if not approval_data:
            # Agent doesn't provide approval data, skip approval
            return result_state

        # Create approval request
        async for db in get_async_db():
            try:
                approval = await approval_manager.create_approval_request(
                    db=db,
                    run_id=UUID(state["run_id"]),
                    agent_name=agent_name,
                    approval_type=approval_data["type"],
                    data=approval_data["data"],
                    options=approval_data["options"],
                    timeout_seconds=self.approval_config.timeout_seconds if self.approval_config else None
                )

                # Wait for user decision
                decision = await approval_manager.wait_for_approval(
                    db=db,
                    approval_id=approval.approval_id,
                    timeout=self.approval_config.timeout_seconds if self.approval_config else None,
                    auto_approve_on_timeout=self.approval_config.auto_approve_on_timeout if self.approval_config else False
                )

                if not decision:
                    # Timeout without decision
                    state["status"] = "paused_awaiting_approval"
                    state["metadata"]["pending_approval_id"] = str(approval.approval_id)
                    return state

                # Handle decision
                if decision.action == "approve":
                    # Continue with current state
                    return result_state

                elif decision.action == "reject":
                    # Apply modifications and retry agent
                    if decision.modifications:
                        state = await self._apply_modifications(agent, state, decision.modifications)
                    # Retry agent execution
                    return await agent.execute(state)

                elif decision.action == "skip":
                    # Skip this agent, return original state
                    return state

                return result_state

            finally:
                await db.close()
            break

        return result_state

    async def _get_approval_data(
        self,
        agent: BaseAgent,
        state: WorkflowState
    ) -> Optional[Dict[str, Any]]:
        """
        Get approval data from agent.

        Args:
            agent: Agent instance
            state: Current state

        Returns:
            Dict with approval data or None
        """
        # Check if agent has prepare_approval_data method
        if not hasattr(agent, 'prepare_approval_data'):
            return None

        try:
            data = await agent.prepare_approval_data(state)
            return data
        except Exception as e:
            print(f"Error getting approval data from {agent.name}: {e}")
            return None

    async def _apply_modifications(
        self,
        agent: BaseAgent,
        state: WorkflowState,
        modifications: Dict[str, Any]
    ) -> WorkflowState:
        """
        Apply user modifications to state.

        Args:
            agent: Agent instance
            state: Current state
            modifications: Modifications to apply

        Returns:
            WorkflowState: Modified state
        """
        # Check if agent has apply_user_modifications method
        if hasattr(agent, 'apply_user_modifications'):
            try:
                state = await agent.apply_user_modifications(state, modifications)
            except Exception as e:
                print(f"Error applying modifications in {agent.name}: {e}")
                # Fallback: apply modifications directly to state
                state.update(modifications)
        else:
            # Fallback: apply modifications directly to state
            state.update(modifications)

        return state

    async def save_workflow_state(self, state: WorkflowState):
        """
        Save workflow state to database for pause/resume.

        Args:
            state: Current workflow state
        """
        from sqlalchemy import update
        from src.models.database import Run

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

    async def resume_workflow(self, run_id: UUID) -> Optional[WorkflowState]:
        """
        Resume a paused workflow.

        Args:
            run_id: Run identifier

        Returns:
            WorkflowState: Restored state or None
        """
        from sqlalchemy import select
        from src.models.database import Run

        async for db in get_async_db():
            try:
                result = await db.execute(
                    select(Run).where(Run.run_id == run_id)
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
