"""Add approval tables for user interaction workflow.

Revision ID: 20250126_add_approval
Revises: 20240122_initial_schema
Create Date: 2025-01-26 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '20250126_add_approval'
down_revision = '20240122_initial_schema'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Upgrade database schema."""
    # Create approval_requests table
    op.create_table(
        'approval_requests',
        sa.Column('approval_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('run_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('agent_name', sa.String(length=100), nullable=False),
        sa.Column('approval_type', sa.String(length=50), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('data', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('options', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=True),
        sa.Column('expires_at', sa.DateTime(), nullable=True),
        sa.Column('resolved_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['run_id'], ['runs.run_id'], ),
        sa.PrimaryKeyConstraint('approval_id')
    )
    op.create_index(op.f('ix_approval_requests_agent_name'), 'approval_requests', ['agent_name'], unique=False)
    op.create_index(op.f('ix_approval_requests_created_at'), 'approval_requests', ['created_at'], unique=False)
    op.create_index(op.f('ix_approval_requests_run_id'), 'approval_requests', ['run_id'], unique=False)
    op.create_index(op.f('ix_approval_requests_status'), 'approval_requests', ['status'], unique=False)
    
    # Create composite index for efficient queries
    op.create_index(
        'ix_approval_requests_run_status',
        'approval_requests',
        ['run_id', 'status'],
        unique=False
    )

    # Create approval_decisions table
    op.create_table(
        'approval_decisions',
        sa.Column('decision_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('approval_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('action', sa.String(length=50), nullable=False),
        sa.Column('modifications', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('reason', sa.Text(), nullable=True),
        sa.Column('decided_at', sa.DateTime(), server_default=sa.text('now()'), nullable=True),
        sa.Column('decided_by', sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(['approval_id'], ['approval_requests.approval_id'], ),
        sa.PrimaryKeyConstraint('decision_id')
    )
    op.create_index(op.f('ix_approval_decisions_approval_id'), 'approval_decisions', ['approval_id'], unique=True)


def downgrade() -> None:
    """Downgrade database schema."""
    op.drop_index(op.f('ix_approval_decisions_approval_id'), table_name='approval_decisions')
    op.drop_table('approval_decisions')
    
    op.drop_index('ix_approval_requests_run_status', table_name='approval_requests')
    op.drop_index(op.f('ix_approval_requests_status'), table_name='approval_requests')
    op.drop_index(op.f('ix_approval_requests_run_id'), table_name='approval_requests')
    op.drop_index(op.f('ix_approval_requests_created_at'), table_name='approval_requests')
    op.drop_index(op.f('ix_approval_requests_agent_name'), table_name='approval_requests')
    op.drop_table('approval_requests')
