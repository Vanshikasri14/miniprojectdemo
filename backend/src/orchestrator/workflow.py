"""LangGraph workflow orchestrator for ML pipeline."""

import asyncio
from typing import Any, Dict, Optional
from uuid import UUID

from langgraph.graph import StateGraph, END

from src.agents.problem_statement import ProblemStatementAgent
from src.agents.data_collection import DataCollectionAgent
from src.agents.preprocessing import PreprocessingAgent
from src.agents.feature_engineering import FeatureEngineeringAgent
from src.agents.training import TrainingAgent
from src.agents.evaluation import EvaluationAgent
from src.agents.deployment import DeploymentAgent
from src.agents.report_generation import ReportGenerationAgent
from src.agents.base import BaseAgent
from src.orchestrator.state import WorkflowState, mark_completed, mark_failed
from src.services.llm import llm_service
from src.services.storage import storage
from src.services.approval_manager import approval_manager
from src.models.schemas import ApprovalConfig, ApprovalOption


class MLWorkflowOrchestrator:
    """Orchestrator for managing ML workflow using LangGraph."""

    def __init__(self) -> None:
        """Initialize orchestrator with all 8 agents."""
        self.ps_agent = ProblemStatementAgent(llm_service)
        self.data_agent = DataCollectionAgent(llm_service, storage)
        self.prep_agent = PreprocessingAgent(llm_service, storage)
        self.fe_agent = FeatureEngineeringAgent(llm_service, storage)
        self.train_agent = TrainingAgent(llm_service, storage)
        self.eval_agent = EvaluationAgent(llm_service, storage)
        self.deploy_agent = DeploymentAgent(llm_service, storage)
        self.report_agent = ReportGenerationAgent(llm_service, storage)
        
        # Approval configuration
        self.approval_config: Optional[ApprovalConfig] = None
        
        # Build workflow graph
        self.graph = self._build_graph()

    def set_approval_config(self, config: ApprovalConfig):
        """Set approval configuration for workflow."""
        self.approval_config = config

    def _requires_approval(self, agent_name: str) -> bool:
        """Check if agent requires approval based on configuration."""
        if not self.approval_config:
            return False

        if self.approval_config.automation_level == "FULL_AUTO":
            return False

        if self.approval_config.automation_level == "FULL_MANUAL":
            return True

        if self.approval_config.automation_level == "SEMI_AUTO":
            return agent_name in self.approval_config.required_approvals

        return False

    async def _execute_agent_with_approval(
        self,
        agent: BaseAgent,
        state: WorkflowState,
        agent_name: str
    ) -> WorkflowState:
        """Execute agent with approval integration."""
        from src.models.connection import get_async_db
        
        # Execute agent
        result_state = await agent.execute(state)

        # Get approval data from agent
        approval_data = await self._get_approval_data(agent, result_state)
        if not approval_data:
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
                    state["status"] = "paused_awaiting_approval"
                    return state

                if decision.action == "approve":
                    return result_state
                elif decision.action == "reject":
                    if decision.modifications:
                        state = await self._apply_modifications(agent, state, decision.modifications)
                    return await agent.execute(state)
                elif decision.action == "skip":
                    return state

                return result_state

            finally:
                await db.close()
            break

        return result_state

    async def _get_approval_data(self, agent: BaseAgent, state: WorkflowState) -> Optional[Dict[str, Any]]:
        """Get approval data from agent."""
        if not hasattr(agent, 'prepare_approval_data'):
            return None
        try:
            data = await agent.prepare_approval_data(state)
            return data
        except Exception:
            return None

    async def _apply_modifications(
        self,
        agent: BaseAgent,
        state: WorkflowState,
        modifications: Dict[str, Any]
    ) -> WorkflowState:
        """Apply user modifications to state."""
        if hasattr(agent, 'apply_user_modifications'):
            try:
                state = await agent.apply_user_modifications(state, modifications)
            except Exception:
                state.update(modifications)
        else:
            state.update(modifications)
        return state

    def _build_graph(self) -> StateGraph:
        """Build LangGraph workflow with all 8 agents."""
        workflow = StateGraph(WorkflowState)

        # Add nodes for all 8 agents (using _agent suffix to avoid state attribute conflicts)
        workflow.add_node("problem_statement_agent", self._problem_statement_node)
        workflow.add_node("data_collection_agent", self._data_collection_node)
        workflow.add_node("preprocessing_agent", self._preprocessing_node)
        workflow.add_node("feature_engineering_agent", self._feature_engineering_node)
        workflow.add_node("training_agent", self._training_node)
        workflow.add_node("evaluation_agent", self._evaluation_node)
        workflow.add_node("deployment_agent", self._deployment_node)
        workflow.add_node("report_generation_agent", self._report_generation_node)
        workflow.add_node("complete", self._complete_node)

        # Define edges (linear pipeline)
        workflow.set_entry_point("problem_statement_agent")
        workflow.add_edge("problem_statement_agent", "data_collection_agent")
        workflow.add_edge("data_collection_agent", "preprocessing_agent")
        workflow.add_edge("preprocessing_agent", "feature_engineering_agent")
        workflow.add_edge("feature_engineering_agent", "training_agent")
        workflow.add_edge("training_agent", "evaluation_agent")
        workflow.add_edge("evaluation_agent", "deployment_agent")
        workflow.add_edge("deployment_agent", "report_generation_agent")
        workflow.add_edge("report_generation_agent", "complete")
        workflow.add_edge("complete", END)

        return workflow.compile()

    async def _problem_statement_node(self, state: WorkflowState) -> WorkflowState:
        """Execute Problem Statement Agent."""
        try:
            state["current_agent"] = "ProblemStatementAgent"
            state = await self.ps_agent.execute(state)
            return state
        except Exception as e:
            return mark_failed(state, f"Problem Statement Agent failed: {str(e)}")

    async def _data_collection_node(self, state: WorkflowState) -> WorkflowState:
        """Execute Data Collection Agent."""
        try:
            state["current_agent"] = "DataCollectionAgent"
            # Execute with approval if configured
            if self.approval_config and self._requires_approval("DataCollectionAgent"):
                state = await self._execute_agent_with_approval(
                    self.data_agent, state, "DataCollectionAgent"
                )
            else:
                state = await self.data_agent.execute(state)
            return state
        except Exception as e:
            return mark_failed(state, f"Data Collection Agent failed: {str(e)}")

    async def _preprocessing_node(self, state: WorkflowState) -> WorkflowState:
        """Execute Preprocessing Agent."""
        try:
            state["current_agent"] = "PreprocessingAgent"
            # Execute with approval if configured
            if self.approval_config and self._requires_approval("PreprocessingAgent"):
                state = await self._execute_agent_with_approval(
                    self.prep_agent, state, "PreprocessingAgent"
                )
            else:
                state = await self.prep_agent.execute(state)
            return state
        except Exception as e:
            return mark_failed(state, f"Preprocessing Agent failed: {str(e)}")

    async def _feature_engineering_node(self, state: WorkflowState) -> WorkflowState:
        """Execute Feature Engineering Agent."""
        try:
            state["current_agent"] = "FeatureEngineeringAgent"
            # Execute with approval if configured
            if self.approval_config and self._requires_approval("FeatureEngineeringAgent"):
                state = await self._execute_agent_with_approval(
                    self.fe_agent, state, "FeatureEngineeringAgent"
                )
            else:
                state = await self.fe_agent.execute(state)
            return state
        except Exception as e:
            return mark_failed(state, f"Feature Engineering Agent failed: {str(e)}")

    async def _training_node(self, state: WorkflowState) -> WorkflowState:
        """Execute Training Agent."""
        try:
            state["current_agent"] = "TrainingAgent"
            # Execute with approval if configured
            if self.approval_config and self._requires_approval("TrainingAgent"):
                state = await self._execute_agent_with_approval(
                    self.train_agent, state, "TrainingAgent"
                )
            else:
                state = await self.train_agent.execute(state)
            return state
        except Exception as e:
            return mark_failed(state, f"Training Agent failed: {str(e)}")

    async def _evaluation_node(self, state: WorkflowState) -> WorkflowState:
        """Execute Evaluation Agent."""
        try:
            state["current_agent"] = "EvaluationAgent"
            state = await self.eval_agent.execute(state)
            return state
        except Exception as e:
            return mark_failed(state, f"Evaluation Agent failed: {str(e)}")

    async def _deployment_node(self, state: WorkflowState) -> WorkflowState:
        """Execute Deployment Agent."""
        try:
            state["current_agent"] = "DeploymentAgent"
            # Execute with approval if configured
            if self.approval_config and self._requires_approval("DeploymentAgent"):
                state = await self._execute_agent_with_approval(
                    self.deploy_agent, state, "DeploymentAgent"
                )
            else:
                state = await self.deploy_agent.execute(state)
            return state
        except Exception as e:
            return mark_failed(state, f"Deployment Agent failed: {str(e)}")

    async def _report_generation_node(self, state: WorkflowState) -> WorkflowState:
        """Execute Report Generation Agent."""
        try:
            state["current_agent"] = "ReportGenerationAgent"
            state = await self.report_agent.execute(state)
            return state
        except Exception as e:
            return mark_failed(state, f"Report Generation Agent failed: {str(e)}")

    async def _complete_node(self, state: WorkflowState) -> WorkflowState:
        """Mark workflow as complete."""
        return mark_completed(state)

    async def execute(self, initial_state: WorkflowState) -> WorkflowState:
        """
        Execute complete workflow.
        
        Args:
            initial_state: Initial workflow state
        
        Returns:
            WorkflowState: Final state after execution
        """
        try:
            # Execute workflow
            result = await self.graph.ainvoke(initial_state)
            return result
        except Exception as e:
            return mark_failed(initial_state, f"Workflow execution failed: {str(e)}")

    async def execute_with_retry(
        self,
        initial_state: WorkflowState,
        max_retries: int = 3
    ) -> WorkflowState:
        """
        Execute workflow with retry logic.
        
        Args:
            initial_state: Initial workflow state
            max_retries: Maximum number of retries
        
        Returns:
            WorkflowState: Final state
        """
        for attempt in range(max_retries):
            try:
                result = await self.execute(initial_state)
                
                if result["status"] != "failed":
                    return result
                
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt
                    print(f"Workflow failed (attempt {attempt + 1}/{max_retries}). Retrying in {wait_time}s...")
                    await asyncio.sleep(wait_time)
                
            except Exception as e:
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt
                    print(f"Workflow error (attempt {attempt + 1}/{max_retries}): {e}. Retrying in {wait_time}s...")
                    await asyncio.sleep(wait_time)
                else:
                    return mark_failed(initial_state, f"Workflow failed after {max_retries} attempts: {str(e)}")
        
        return mark_failed(initial_state, f"Workflow failed after {max_retries} attempts")


# Global orchestrator instance
orchestrator = MLWorkflowOrchestrator()
