"""Integration tests for workflow with approval steps."""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

from src.orchestrator.workflow import MLWorkflowOrchestrator
from src.orchestrator.state import create_initial_state
from src.models.schemas import ApprovalConfig


@pytest.fixture
def orchestrator():
    """Create workflow orchestrator instance."""
    return MLWorkflowOrchestrator()


@pytest.fixture
def mock_approval_manager():
    """Mock approval manager."""
    with patch('src.orchestrator.workflow.approval_manager') as mock:
        yield mock


@pytest.mark.asyncio
async def test_workflow_full_auto_no_approvals(orchestrator):
    """Test workflow in FULL_AUTO mode requires no approvals."""
    # Arrange
    config = ApprovalConfig(
        automation_level="FULL_AUTO",
        required_approvals=[],
        timeout_seconds=None,
        auto_approve_on_timeout=False
    )
    orchestrator.set_approval_config(config)
    
    # Act & Assert
    assert not orchestrator._requires_approval("DataCollectionAgent")
    assert not orchestrator._requires_approval("PreprocessingAgent")
    assert not orchestrator._requires_approval("TrainingAgent")


@pytest.mark.asyncio
async def test_workflow_full_manual_all_approvals(orchestrator):
    """Test workflow in FULL_MANUAL mode requires all approvals."""
    # Arrange
    config = ApprovalConfig(
        automation_level="FULL_MANUAL",
        required_approvals=[],
        timeout_seconds=None,
        auto_approve_on_timeout=False
    )
    orchestrator.set_approval_config(config)
    
    # Act & Assert
    assert orchestrator._requires_approval("DataCollectionAgent")
    assert orchestrator._requires_approval("PreprocessingAgent")
    assert orchestrator._requires_approval("TrainingAgent")
    assert orchestrator._requires_approval("DeploymentAgent")


@pytest.mark.asyncio
async def test_workflow_semi_auto_selective_approvals(orchestrator):
    """Test workflow in SEMI_AUTO mode requires only specified approvals."""
    # Arrange
    config = ApprovalConfig(
        automation_level="SEMI_AUTO",
        required_approvals=["DataCollectionAgent", "DeploymentAgent"],
        timeout_seconds=None,
        auto_approve_on_timeout=False
    )
    orchestrator.set_approval_config(config)
    
    # Act & Assert
    assert orchestrator._requires_approval("DataCollectionAgent")
    assert not orchestrator._requires_approval("PreprocessingAgent")
    assert not orchestrator._requires_approval("TrainingAgent")
    assert orchestrator._requires_approval("DeploymentAgent")


@pytest.mark.asyncio
async def test_workflow_pause_at_approval(orchestrator, mock_approval_manager):
    """Test workflow pauses when approval is pending."""
    # Arrange
    config = ApprovalConfig(
        automation_level="SEMI_AUTO",
        required_approvals=["DataCollectionAgent"],
        timeout_seconds=300,
        auto_approve_on_timeout=False
    )
    orchestrator.set_approval_config(config)
    
    state = create_initial_state(
        user_id="test_user",
        mode="ps_provided",
        problem_statement="Test problem",
        automation_level="SEMI_AUTO"
    )
    
    # Mock agent with approval data
    mock_agent = AsyncMock()
    mock_agent.name = "DataCollectionAgent"
    mock_agent.execute = AsyncMock(return_value=state)
    mock_agent.prepare_approval_data = AsyncMock(return_value={
        "type": "data_review",
        "data": {"preview": "test"},
        "options": []
    })
    
    # Mock approval manager to return None (timeout)
    mock_approval_manager.create_approval_request = AsyncMock()
    mock_approval_manager.wait_for_approval = AsyncMock(return_value=None)
    
    # Act
    result_state = await orchestrator._execute_agent_with_approval(
        mock_agent, state, "DataCollectionAgent"
    )
    
    # Assert
    assert result_state["status"] == "paused_awaiting_approval"


@pytest.mark.asyncio
async def test_workflow_resume_after_approval(orchestrator, mock_approval_manager):
    """Test workflow resumes after approval is granted."""
    # Arrange
    config = ApprovalConfig(
        automation_level="SEMI_AUTO",
        required_approvals=["DataCollectionAgent"],
        timeout_seconds=300,
        auto_approve_on_timeout=False
    )
    orchestrator.set_approval_config(config)
    
    state = create_initial_state(
        user_id="test_user",
        mode="ps_provided",
        problem_statement="Test problem",
        automation_level="SEMI_AUTO"
    )
    
    # Mock agent
    mock_agent = AsyncMock()
    mock_agent.name = "DataCollectionAgent"
    mock_agent.execute = AsyncMock(return_value=state)
    mock_agent.prepare_approval_data = AsyncMock(return_value={
        "type": "data_review",
        "data": {"preview": "test"},
        "options": []
    })
    
    # Mock approval decision (approve)
    mock_decision = MagicMock()
    mock_decision.action = "approve"
    mock_decision.modifications = None
    
    mock_approval_manager.create_approval_request = AsyncMock()
    mock_approval_manager.wait_for_approval = AsyncMock(return_value=mock_decision)
    
    # Act
    result_state = await orchestrator._execute_agent_with_approval(
        mock_agent, state, "DataCollectionAgent"
    )
    
    # Assert
    assert result_state["status"] == "in_progress"


@pytest.mark.asyncio
async def test_workflow_reject_and_retry(orchestrator, mock_approval_manager):
    """Test workflow retries agent when approval is rejected."""
    # Arrange
    config = ApprovalConfig(
        automation_level="SEMI_AUTO",
        required_approvals=["DataCollectionAgent"],
        timeout_seconds=300,
        auto_approve_on_timeout=False
    )
    orchestrator.set_approval_config(config)
    
    state = create_initial_state(
        user_id="test_user",
        mode="ps_provided",
        problem_statement="Test problem",
        automation_level="SEMI_AUTO"
    )
    
    # Mock agent
    mock_agent = AsyncMock()
    mock_agent.name = "DataCollectionAgent"
    mock_agent.execute = AsyncMock(return_value=state)
    mock_agent.prepare_approval_data = AsyncMock(return_value={
        "type": "data_review",
        "data": {"preview": "test"},
        "options": []
    })
    mock_agent.apply_user_modifications = AsyncMock(return_value=state)
    
    # Mock approval decision (reject with modifications)
    mock_decision = MagicMock()
    mock_decision.action = "reject"
    mock_decision.modifications = {"param": "new_value"}
    
    mock_approval_manager.create_approval_request = AsyncMock()
    mock_approval_manager.wait_for_approval = AsyncMock(return_value=mock_decision)
    
    # Act
    result_state = await orchestrator._execute_agent_with_approval(
        mock_agent, state, "DataCollectionAgent"
    )
    
    # Assert
    # Agent should be executed twice (initial + retry)
    assert mock_agent.execute.call_count == 2
    mock_agent.apply_user_modifications.assert_called_once()


@pytest.mark.asyncio
async def test_workflow_skip_agent(orchestrator, mock_approval_manager):
    """Test workflow skips agent when user chooses skip."""
    # Arrange
    config = ApprovalConfig(
        automation_level="SEMI_AUTO",
        required_approvals=["DataCollectionAgent"],
        timeout_seconds=300,
        auto_approve_on_timeout=False
    )
    orchestrator.set_approval_config(config)
    
    original_state = create_initial_state(
        user_id="test_user",
        mode="ps_provided",
        problem_statement="Test problem",
        automation_level="SEMI_AUTO"
    )
    
    modified_state = original_state.copy()
    modified_state["dataset_uri"] = "new_dataset"
    
    # Mock agent
    mock_agent = AsyncMock()
    mock_agent.name = "DataCollectionAgent"
    mock_agent.execute = AsyncMock(return_value=modified_state)
    mock_agent.prepare_approval_data = AsyncMock(return_value={
        "type": "data_review",
        "data": {"preview": "test"},
        "options": []
    })
    
    # Mock approval decision (skip)
    mock_decision = MagicMock()
    mock_decision.action = "skip"
    mock_decision.modifications = None
    
    mock_approval_manager.create_approval_request = AsyncMock()
    mock_approval_manager.wait_for_approval = AsyncMock(return_value=mock_decision)
    
    # Act
    result_state = await orchestrator._execute_agent_with_approval(
        mock_agent, original_state, "DataCollectionAgent"
    )
    
    # Assert
    # Should return original state (not modified state)
    assert "dataset_uri" not in result_state


@pytest.mark.asyncio
async def test_workflow_auto_approve_on_timeout(orchestrator, mock_approval_manager):
    """Test workflow auto-approves when timeout occurs with auto_approve enabled."""
    # Arrange
    config = ApprovalConfig(
        automation_level="SEMI_AUTO",
        required_approvals=["DataCollectionAgent"],
        timeout_seconds=1,
        auto_approve_on_timeout=True
    )
    orchestrator.set_approval_config(config)
    
    state = create_initial_state(
        user_id="test_user",
        mode="ps_provided",
        problem_statement="Test problem",
        automation_level="SEMI_AUTO"
    )
    
    # Mock agent
    mock_agent = AsyncMock()
    mock_agent.name = "DataCollectionAgent"
    mock_agent.execute = AsyncMock(return_value=state)
    mock_agent.prepare_approval_data = AsyncMock(return_value={
        "type": "data_review",
        "data": {"preview": "test"},
        "options": []
    })
    
    # Mock approval manager to simulate auto-approve
    mock_decision = MagicMock()
    mock_decision.action = "approve"
    mock_decision.modifications = None
    mock_decision.reason = "Auto-approved due to timeout"
    
    mock_approval_manager.create_approval_request = AsyncMock()
    mock_approval_manager.wait_for_approval = AsyncMock(return_value=mock_decision)
    
    # Act
    result_state = await orchestrator._execute_agent_with_approval(
        mock_agent, state, "DataCollectionAgent"
    )
    
    # Assert
    assert result_state["status"] == "in_progress"


@pytest.mark.asyncio
async def test_get_approval_data_no_method(orchestrator):
    """Test getting approval data from agent without prepare_approval_data method."""
    # Arrange
    mock_agent = AsyncMock()
    mock_agent.name = "TestAgent"
    # Don't add prepare_approval_data method
    
    state = create_initial_state(
        user_id="test_user",
        mode="ps_provided",
        problem_statement="Test problem"
    )
    
    # Act
    result = await orchestrator._get_approval_data(mock_agent, state)
    
    # Assert
    assert result is None


@pytest.mark.asyncio
async def test_apply_modifications_with_method(orchestrator):
    """Test applying modifications when agent has apply_user_modifications method."""
    # Arrange
    mock_agent = AsyncMock()
    mock_agent.name = "TestAgent"
    
    modified_state = {"test": "modified"}
    mock_agent.apply_user_modifications = AsyncMock(return_value=modified_state)
    
    state = create_initial_state(
        user_id="test_user",
        mode="ps_provided",
        problem_statement="Test problem"
    )
    
    modifications = {"param": "value"}
    
    # Act
    result = await orchestrator._apply_modifications(mock_agent, state, modifications)
    
    # Assert
    mock_agent.apply_user_modifications.assert_called_once_with(state, modifications)
    assert result == modified_state


@pytest.mark.asyncio
async def test_apply_modifications_without_method(orchestrator):
    """Test applying modifications when agent doesn't have apply_user_modifications method."""
    # Arrange
    mock_agent = AsyncMock()
    mock_agent.name = "TestAgent"
    # Don't add apply_user_modifications method
    
    state = create_initial_state(
        user_id="test_user",
        mode="ps_provided",
        problem_statement="Test problem"
    )
    
    modifications = {"new_param": "new_value"}
    
    # Act
    result = await orchestrator._apply_modifications(mock_agent, state, modifications)
    
    # Assert
    assert result["new_param"] == "new_value"
