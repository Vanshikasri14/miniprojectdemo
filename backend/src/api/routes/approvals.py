"""API routes for approval management."""

from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.connection import get_async_db
from src.models.schemas import (
    ApprovalRequestResponse,
    ApprovalDecisionCreate,
    ApprovalDecisionResponse,
    ApprovalHistoryResponse
)
from src.services.approval_manager import approval_manager

router = APIRouter(prefix="/approvals", tags=["approvals"])


@router.post("/{approval_id}/approve", response_model=ApprovalDecisionResponse)
async def approve_request(
    approval_id: UUID,
    reason: Optional[str] = None,
    modifications: Optional[dict] = None,
    db: AsyncSession = Depends(get_async_db)
):
    """
    Approve an approval request.
    
    Args:
        approval_id: Approval request ID
        reason: Optional reason for approval
        modifications: Optional modifications to apply
        db: Database session
    
    Returns:
        ApprovalDecisionResponse: Created decision
    """
    try:
        decision = await approval_manager.submit_approval(
            db=db,
            approval_id=approval_id,
            action="approve",
            modifications=modifications,
            reason=reason,
            decided_by="user"  # TODO: Get from auth context
        )
        
        return ApprovalDecisionResponse(
            decision_id=decision.decision_id,
            approval_id=decision.approval_id,
            action=decision.action,
            modifications=decision.modifications,
            reason=decision.reason,
            decided_at=decision.decided_at,
            decided_by=decision.decided_by
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to approve: {str(e)}")


@router.post("/{approval_id}/reject", response_model=ApprovalDecisionResponse)
async def reject_request(
    approval_id: UUID,
    reason: Optional[str] = None,
    modifications: Optional[dict] = None,
    db: AsyncSession = Depends(get_async_db)
):
    """
    Reject an approval request with optional modifications.
    
    Args:
        approval_id: Approval request ID
        reason: Optional reason for rejection
        modifications: Optional modifications to apply
        db: Database session
    
    Returns:
        ApprovalDecisionResponse: Created decision
    """
    try:
        decision = await approval_manager.submit_approval(
            db=db,
            approval_id=approval_id,
            action="reject",
            modifications=modifications,
            reason=reason,
            decided_by="user"  # TODO: Get from auth context
        )
        
        return ApprovalDecisionResponse(
            decision_id=decision.decision_id,
            approval_id=decision.approval_id,
            action=decision.action,
            modifications=decision.modifications,
            reason=decision.reason,
            decided_at=decision.decided_at,
            decided_by=decision.decided_by
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to reject: {str(e)}")


@router.post("/{approval_id}/skip", response_model=ApprovalDecisionResponse)
async def skip_request(
    approval_id: UUID,
    reason: Optional[str] = None,
    db: AsyncSession = Depends(get_async_db)
):
    """
    Skip an approval request.
    
    Args:
        approval_id: Approval request ID
        reason: Optional reason for skipping
        db: Database session
    
    Returns:
        ApprovalDecisionResponse: Created decision
    """
    try:
        decision = await approval_manager.submit_approval(
            db=db,
            approval_id=approval_id,
            action="skip",
            modifications=None,
            reason=reason,
            decided_by="user"  # TODO: Get from auth context
        )
        
        return ApprovalDecisionResponse(
            decision_id=decision.decision_id,
            approval_id=decision.approval_id,
            action=decision.action,
            modifications=decision.modifications,
            reason=decision.reason,
            decided_at=decision.decided_at,
            decided_by=decision.decided_by
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to skip: {str(e)}")


@router.get("/runs/{run_id}/pending", response_model=List[ApprovalRequestResponse])
async def get_pending_approvals(
    run_id: UUID,
    db: AsyncSession = Depends(get_async_db)
):
    """
    Get all pending approval requests for a run.
    
    Args:
        run_id: Run ID
        db: Database session
    
    Returns:
        List[ApprovalRequestResponse]: List of pending approvals
    """
    try:
        approvals = await approval_manager.get_pending_approvals(db, run_id)
        
        return [
            ApprovalRequestResponse(
                approval_id=approval.approval_id,
                run_id=approval.run_id,
                agent_name=approval.agent_name,
                approval_type=approval.approval_type,
                status=approval.status,
                data=approval.data,
                options=approval.options,
                created_at=approval.created_at,
                expires_at=approval.expires_at,
                resolved_at=approval.resolved_at
            )
            for approval in approvals
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get pending approvals: {str(e)}")


@router.get("/runs/{run_id}/history", response_model=List[ApprovalHistoryResponse])
async def get_approval_history(
    run_id: UUID,
    db: AsyncSession = Depends(get_async_db)
):
    """
    Get complete approval history for a run.
    
    Args:
        run_id: Run ID
        db: Database session
    
    Returns:
        List[ApprovalHistoryResponse]: List of approval history entries
    """
    try:
        history = await approval_manager.get_approval_history(db, run_id)
        
        return [
            ApprovalHistoryResponse(
                approval=ApprovalRequestResponse(
                    approval_id=approval.approval_id,
                    run_id=approval.run_id,
                    agent_name=approval.agent_name,
                    approval_type=approval.approval_type,
                    status=approval.status,
                    data=approval.data,
                    options=approval.options,
                    created_at=approval.created_at,
                    expires_at=approval.expires_at,
                    resolved_at=approval.resolved_at
                ),
                decision=ApprovalDecisionResponse(
                    decision_id=decision.decision_id,
                    approval_id=decision.approval_id,
                    action=decision.action,
                    modifications=decision.modifications,
                    reason=decision.reason,
                    decided_at=decision.decided_at,
                    decided_by=decision.decided_by
                ) if decision else None
            )
            for approval, decision in history
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get approval history: {str(e)}")
