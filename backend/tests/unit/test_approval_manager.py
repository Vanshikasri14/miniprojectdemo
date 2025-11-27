"""Unit tests for ApprovalManager service."""

import asyncio
import pytest
import uuid
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, MagicMock, patch

from src.services.approval_manager import ApprovalManager
from src.models.database import ApprovalRequest, ApprovalDecision
from src.models.schemas import ApprovalOption


@pytest.fixture
def approval_manager():
    """Create ApprovalManager instance."""
    return ApprovalManager()


@pytest.fixture
def mock_db():
    """Create mock database session."""
    db = AsyncMock()
    db.commit = AsyncMock()
    db.refresh = AsyncMock()
    db.add = MagicMock()
    db.execute = AsyncMock()
    return db


@pytest.fixture
def sample_approval_data():
    """Sample approval request data."""
    return {
        "run_id": uuid.uuid4(),
        "agent_name": "DataCollectionAgent",
        "approval_type": "data_review",
        "data": {
            "dataset_preview": {"rows": 100, "columns": 5},
            "statistics": {"mean": 50, "std": 10}
        },
        "options": [
            ApprovalOption(label="Accept", value="approve", is_default=True),
            ApprovalOption(label="Regenerate", value="reject"),
            ApprovalOption(label="Skip", value="skip")
        ]
    }


@pytest.mark.asyncio
async def test_create_approval_request(approval_manager, mock_db, sample_approval_data):
    """Test creating an approval request."""
    # Arrange
    run_id = sample_approval_data["run_id"]
    
    # Act
    approval = await approval_manager.create_approval_request(
        db=mock_db,
        run_id=run_id,
        agent_name=sample_approval_data["agent_name"],
        approval_type=sample_approval_data["approval_type"],
        data=sample_approval_data["data"],
        options=sample_approval_data["options"]
    )
    
    # Assert
    assert approval.run_id == run_id
    assert approval.agent_name == "DataCollectionAgent"
    assert approval.approval_type == "data_review"
    assert approval.status == "pending"
    assert approval.data == sample_approval_data["data"]
    mock_db.add.assert_called_once()
    mock_db.commit.assert_called_once()


@pytest.mark.asyncio
async def test_create_approval_with_timeout(approval_manager, mock_db, sample_approval_data):
    """Test creating approval request with timeout."""
    # Arrange
    timeout_seconds = 300
    before_time = datetime.utcnow()
    
    # Act
    approval = await approval_manager.create_approval_request(
        db=mock_db,
        run_id=sample_approval_data["run_id"],
        agent_name=sample_approval_data["agent_name"],
        approval_type=sample_approval_data["approval_type"],
        data=sample_approval_data["data"],
        options=sample_approval_data["options"],
        timeout_seconds=timeout_seconds
    )
    
    # Assert
    assert approval.expires_at is not None
    expected_expiry = before_time + timedelta(seconds=timeout_seconds)
    assert abs((approval.expires_at - expected_expiry).total_seconds()) < 2


@pytest.mark.asyncio
async def test_submit_approval_approve(approval_manager, mock_db):
    """Test submitting an approval decision (approve)."""
    # Arrange
    approval_id = uuid.uuid4()
    run_id = uuid.uuid4()
    
    # Mock existing approval
    mock_approval = ApprovalRequest(
        approval_id=approval_id,
        run_id=run_id,
        agent_name="TestAgent",
        approval_type="data_review",
        status="pending",
        data={},
        options=[]
    )
    
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_approval
    mock_db.execute.return_value = mock_result
    
    # Act
    decision = await approval_manager.submit_approval(
        db=mock_db,
        approval_id=approval_id,
        action="approve",
        modifications=None,
        reason="Looks good",
        decided_by="user123"
    )
    
    # Assert
    assert decision.approval_id == approval_id
    assert decision.action == "approve"
    assert decision.reason == "Looks good"
    assert decision.decided_by == "user123"
    mock_db.add.assert_called_once()
    assert mock_db.commit.call_count >= 1


@pytest.mark.asyncio
async def test_submit_approval_with_modifications(approval_manager, mock_db):
    """Test submitting approval with modifications."""
    # Arrange
    approval_id = uuid.uuid4()
    modifications = {"param1": "new_value", "param2": 100}
    
    mock_approval = ApprovalRequest(
        approval_id=approval_id,
        run_id=uuid.uuid4(),
        agent_name="TestAgent",
        approval_type="config_review",
        status="pending",
        data={},
        options=[]
    )
    
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_approval
    mock_db.execute.return_value = mock_result
    
    # Act
    decision = await approval_manager.submit_approval(
        db=mock_db,
        approval_id=approval_id,
        action="reject",
        modifications=modifications,
        reason="Need changes",
        decided_by="user123"
    )
    
    # Assert
    assert decision.modifications == modifications
    assert decision.action == "reject"


@pytest.mark.asyncio
async def test_submit_approval_not_found(approval_manager, mock_db):
    """Test submitting approval for non-existent request."""
    # Arrange
    approval_id = uuid.uuid4()
    
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = None
    mock_db.execute.return_value = mock_result
    
    # Act & Assert
    with pytest.raises(ValueError, match="not found"):
        await approval_manager.submit_approval(
            db=mock_db,
            approval_id=approval_id,
            action="approve"
        )


@pytest.mark.asyncio
async def test_submit_approval_not_pending(approval_manager, mock_db):
    """Test submitting approval for non-pending request."""
    # Arrange
    approval_id = uuid.uuid4()
    
    mock_approval = ApprovalRequest(
        approval_id=approval_id,
        run_id=uuid.uuid4(),
        agent_name="TestAgent",
        approval_type="data_review",
        status="approved",  # Already approved
        data={},
        options=[]
    )
    
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_approval
    mock_db.execute.return_value = mock_result
    
    # Act & Assert
    with pytest.raises(ValueError, match="not pending"):
        await approval_manager.submit_approval(
            db=mock_db,
            approval_id=approval_id,
            action="approve"
        )


@pytest.mark.asyncio
async def test_wait_for_approval_with_decision(approval_manager, mock_db):
    """Test waiting for approval that gets decided."""
    # Arrange
    approval_id = uuid.uuid4()
    
    # Mock decision
    mock_decision = ApprovalDecision(
        decision_id=uuid.uuid4(),
        approval_id=approval_id,
        action="approve",
        decided_at=datetime.utcnow()
    )
    
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_decision
    mock_db.execute.return_value = mock_result
    
    # Simulate decision being made after short delay
    async def simulate_decision():
        await asyncio.sleep(0.1)
        approval_id_str = str(approval_id)
        if approval_id_str in approval_manager._pending_approvals:
            approval_manager._pending_approvals[approval_id_str].set()
    
    # Act
    decision_task = asyncio.create_task(
        approval_manager.wait_for_approval(mock_db, approval_id, timeout=5)
    )
    simulate_task = asyncio.create_task(simulate_decision())
    
    decision = await decision_task
    await simulate_task
    
    # Assert
    assert decision is not None
    assert decision.action == "approve"


@pytest.mark.asyncio
async def test_wait_for_approval_timeout_no_auto_approve(approval_manager, mock_db):
    """Test waiting for approval with timeout and no auto-approve."""
    # Arrange
    approval_id = uuid.uuid4()
    
    # Act
    decision = await approval_manager.wait_for_approval(
        db=mock_db,
        approval_id=approval_id,
        timeout=0.1,  # Very short timeout
        auto_approve_on_timeout=False
    )
    
    # Assert
    assert decision is None
    # Should have marked as expired
    assert mock_db.execute.called


@pytest.mark.asyncio
async def test_get_pending_approvals(approval_manager, mock_db):
    """Test getting pending approvals for a run."""
    # Arrange
    run_id = uuid.uuid4()
    
    mock_approvals = [
        ApprovalRequest(
            approval_id=uuid.uuid4(),
            run_id=run_id,
            agent_name="Agent1",
            approval_type="data_review",
            status="pending",
            data={},
            options=[]
        ),
        ApprovalRequest(
            approval_id=uuid.uuid4(),
            run_id=run_id,
            agent_name="Agent2",
            approval_type="config_review",
            status="pending",
            data={},
            options=[]
        )
    ]
    
    mock_result = MagicMock()
    mock_scalars = MagicMock()
    mock_scalars.all.return_value = mock_approvals
    mock_result.scalars.return_value = mock_scalars
    mock_db.execute.return_value = mock_result
    
    # Act
    approvals = await approval_manager.get_pending_approvals(mock_db, run_id)
    
    # Assert
    assert len(approvals) == 2
    assert all(a.status == "pending" for a in approvals)


@pytest.mark.asyncio
async def test_get_approval_history(approval_manager, mock_db):
    """Test getting complete approval history."""
    # Arrange
    run_id = uuid.uuid4()
    approval_id1 = uuid.uuid4()
    approval_id2 = uuid.uuid4()
    
    mock_approvals = [
        ApprovalRequest(
            approval_id=approval_id1,
            run_id=run_id,
            agent_name="Agent1",
            approval_type="data_review",
            status="approved",
            data={},
            options=[]
        ),
        ApprovalRequest(
            approval_id=approval_id2,
            run_id=run_id,
            agent_name="Agent2",
            approval_type="config_review",
            status="pending",
            data={},
            options=[]
        )
    ]
    
    mock_decision = ApprovalDecision(
        decision_id=uuid.uuid4(),
        approval_id=approval_id1,
        action="approve",
        decided_at=datetime.utcnow()
    )
    
    # Mock execute to return different results
    call_count = [0]
    
    async def mock_execute_side_effect(*args, **kwargs):
        call_count[0] += 1
        mock_result = MagicMock()
        
        if call_count[0] == 1:
            # First call: get approvals
            mock_scalars = MagicMock()
            mock_scalars.all.return_value = mock_approvals
            mock_result.scalars.return_value = mock_scalars
        else:
            # Subsequent calls: get decisions
            if call_count[0] == 2:
                mock_result.scalar_one_or_none.return_value = mock_decision
            else:
                mock_result.scalar_one_or_none.return_value = None
        
        return mock_result
    
    mock_db.execute.side_effect = mock_execute_side_effect
    
    # Act
    history = await approval_manager.get_approval_history(mock_db, run_id)
    
    # Assert
    assert len(history) == 2
    assert history[0][0].approval_id == approval_id1
    assert history[0][1] is not None  # Has decision
    assert history[1][0].approval_id == approval_id2
    assert history[1][1] is None  # No decision yet


@pytest.mark.asyncio
async def test_cancel_pending_approvals(approval_manager, mock_db):
    """Test cancelling all pending approvals."""
    # Arrange
    run_id = uuid.uuid4()
    
    mock_result = MagicMock()
    mock_result.rowcount = 3
    mock_db.execute.return_value = mock_result
    
    # Act
    cancelled_count = await approval_manager.cancel_pending_approvals(mock_db, run_id)
    
    # Assert
    assert cancelled_count == 3
    mock_db.commit.assert_called_once()
