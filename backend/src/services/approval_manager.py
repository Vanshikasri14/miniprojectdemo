"""Approval Manager service for handling user approvals in workflow."""

import asyncio
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.database import ApprovalRequest, ApprovalDecision
from src.models.schemas import ApprovalOption, ApprovalRequestCreate


class ApprovalManager:
    """Manages approval requests and user decisions."""

    def __init__(self):
        """Initialize ApprovalManager."""
        self._pending_approvals: Dict[str, asyncio.Event] = {}

    async def create_approval_request(
        self,
        db: AsyncSession,
        run_id: UUID,
        agent_name: str,
        approval_type: str,
        data: Dict[str, Any],
        options: List[ApprovalOption],
        timeout_seconds: Optional[int] = None
    ) -> ApprovalRequest:
        """
        Create a new approval request.

        Args:
            db: Database session
            run_id: Run identifier
            agent_name: Name of agent requesting approval
            approval_type: Type of approval (data_review, config_review, etc.)
            data: Data to display to user
            options: Available approval options
            timeout_seconds: Optional timeout in seconds

        Returns:
            ApprovalRequest: Created approval request
        """
        approval_id = uuid.uuid4()
        
        # Calculate expiration time if timeout provided
        expires_at = None
        if timeout_seconds:
            expires_at = datetime.utcnow() + timedelta(seconds=timeout_seconds)

        # Convert options to dict format
        options_data = [opt.model_dump() if hasattr(opt, 'model_dump') else opt for opt in options]

        # Create approval request
        approval = ApprovalRequest(
            approval_id=approval_id,
            run_id=run_id,
            agent_name=agent_name,
            approval_type=approval_type,
            status="pending",
            data=data,
            options=options_data,
            created_at=datetime.utcnow(),
            expires_at=expires_at
        )

        db.add(approval)
        await db.commit()
        await db.refresh(approval)

        # Create event for waiting
        self._pending_approvals[str(approval_id)] = asyncio.Event()

        return approval

    async def wait_for_approval(
        self,
        db: AsyncSession,
        approval_id: UUID,
        timeout: Optional[int] = None,
        auto_approve_on_timeout: bool = False
    ) -> Optional[ApprovalDecision]:
        """
        Wait for user to make a decision on approval request.

        Args:
            db: Database session
            approval_id: Approval request identifier
            timeout: Optional timeout in seconds
            auto_approve_on_timeout: Whether to auto-approve on timeout

        Returns:
            ApprovalDecision: User decision, or None if timeout without auto-approve
        """
        approval_id_str = str(approval_id)
        
        # Get or create event
        if approval_id_str not in self._pending_approvals:
            self._pending_approvals[approval_id_str] = asyncio.Event()
        
        event = self._pending_approvals[approval_id_str]

        try:
            # Wait for decision with timeout
            if timeout:
                await asyncio.wait_for(event.wait(), timeout=timeout)
            else:
                await event.wait()

            # Get the decision
            result = await db.execute(
                select(ApprovalDecision).where(
                    ApprovalDecision.approval_id == approval_id
                )
            )
            decision = result.scalar_one_or_none()

            return decision

        except asyncio.TimeoutError:
            # Handle timeout
            if auto_approve_on_timeout:
                # Auto-approve
                decision = await self.submit_approval(
                    db=db,
                    approval_id=approval_id,
                    action="approve",
                    modifications=None,
                    reason="Auto-approved due to timeout",
                    decided_by="system"
                )
                return decision
            else:
                # Mark as expired
                await db.execute(
                    update(ApprovalRequest)
                    .where(ApprovalRequest.approval_id == approval_id)
                    .values(status="expired", resolved_at=datetime.utcnow())
                )
                await db.commit()
                return None

        finally:
            # Clean up event
            if approval_id_str in self._pending_approvals:
                del self._pending_approvals[approval_id_str]

    async def submit_approval(
        self,
        db: AsyncSession,
        approval_id: UUID,
        action: str,
        modifications: Optional[Dict[str, Any]] = None,
        reason: Optional[str] = None,
        decided_by: Optional[str] = None
    ) -> ApprovalDecision:
        """
        Submit a decision for an approval request.

        Args:
            db: Database session
            approval_id: Approval request identifier
            action: Decision action (approve, reject, skip)
            modifications: Optional modifications to apply
            reason: Optional reason for decision
            decided_by: User ID who made the decision

        Returns:
            ApprovalDecision: Created decision
        """
        # Validate approval exists and is pending
        result = await db.execute(
            select(ApprovalRequest).where(
                ApprovalRequest.approval_id == approval_id
            )
        )
        approval = result.scalar_one_or_none()

        if not approval:
            raise ValueError(f"Approval request {approval_id} not found")

        if approval.status != "pending":
            raise ValueError(f"Approval request {approval_id} is not pending (status: {approval.status})")

        # Create decision
        decision = ApprovalDecision(
            decision_id=uuid.uuid4(),
            approval_id=approval_id,
            action=action,
            modifications=modifications,
            reason=reason,
            decided_at=datetime.utcnow(),
            decided_by=decided_by
        )

        db.add(decision)

        # Update approval status
        new_status = action + "d" if action in ["approve", "reject", "skip"] else action
        await db.execute(
            update(ApprovalRequest)
            .where(ApprovalRequest.approval_id == approval_id)
            .values(status=new_status, resolved_at=datetime.utcnow())
        )

        await db.commit()
        await db.refresh(decision)

        # Signal waiting coroutine
        approval_id_str = str(approval_id)
        if approval_id_str in self._pending_approvals:
            self._pending_approvals[approval_id_str].set()

        return decision

    async def get_pending_approvals(
        self,
        db: AsyncSession,
        run_id: UUID
    ) -> List[ApprovalRequest]:
        """
        Get all pending approval requests for a run.

        Args:
            db: Database session
            run_id: Run identifier

        Returns:
            List[ApprovalRequest]: List of pending approvals
        """
        result = await db.execute(
            select(ApprovalRequest)
            .where(
                ApprovalRequest.run_id == run_id,
                ApprovalRequest.status == "pending"
            )
            .order_by(ApprovalRequest.created_at)
        )
        return list(result.scalars().all())

    async def get_approval_history(
        self,
        db: AsyncSession,
        run_id: UUID
    ) -> List[tuple[ApprovalRequest, Optional[ApprovalDecision]]]:
        """
        Get complete approval history for a run.

        Args:
            db: Database session
            run_id: Run identifier

        Returns:
            List of tuples (ApprovalRequest, ApprovalDecision)
        """
        result = await db.execute(
            select(ApprovalRequest)
            .where(ApprovalRequest.run_id == run_id)
            .order_by(ApprovalRequest.created_at)
        )
        approvals = result.scalars().all()

        history = []
        for approval in approvals:
            # Get decision if exists
            decision_result = await db.execute(
                select(ApprovalDecision).where(
                    ApprovalDecision.approval_id == approval.approval_id
                )
            )
            decision = decision_result.scalar_one_or_none()
            history.append((approval, decision))

        return history

    async def cancel_pending_approvals(
        self,
        db: AsyncSession,
        run_id: UUID
    ) -> int:
        """
        Cancel all pending approvals for a run.

        Args:
            db: Database session
            run_id: Run identifier

        Returns:
            int: Number of approvals cancelled
        """
        result = await db.execute(
            update(ApprovalRequest)
            .where(
                ApprovalRequest.run_id == run_id,
                ApprovalRequest.status == "pending"
            )
            .values(status="cancelled", resolved_at=datetime.utcnow())
        )
        await db.commit()

        # Signal all waiting coroutines
        for approval_id_str in list(self._pending_approvals.keys()):
            self._pending_approvals[approval_id_str].set()
            del self._pending_approvals[approval_id_str]

        return result.rowcount


# Global approval manager instance
approval_manager = ApprovalManager()
