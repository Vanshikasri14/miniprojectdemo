"""Initial schema

Revision ID: 001_initial
Revises: 
Create Date: 2024-01-22 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSONB

# revision identifiers, used by Alembic.
revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create runs table
    op.create_table(
        'runs',
        sa.Column('run_id', UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', sa.String(255), nullable=False),
        sa.Column('status', sa.String(50), nullable=False),
        sa.Column('problem_statement', sa.Text),
        sa.Column('task_type', sa.String(50)),
        sa.Column('domain', sa.String(100)),
        sa.Column('current_agent', sa.String(100)),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.func.now()),
        sa.Column('updated_at', sa.TIMESTAMP, server_default=sa.func.now()),
        sa.Column('completed_at', sa.TIMESTAMP),
        sa.Column('preferences', JSONB),
        sa.Column('run_metadata', JSONB)
    )
    
    op.create_index('idx_runs_user_id', 'runs', ['user_id'])
    op.create_index('idx_runs_status', 'runs', ['status'])
    op.create_index('idx_runs_created_at', 'runs', ['created_at'])

    # Create artifacts table
    op.create_table(
        'artifacts',
        sa.Column('artifact_id', UUID(as_uuid=True), primary_key=True),
        sa.Column('run_id', UUID(as_uuid=True), nullable=False),
        sa.Column('artifact_type', sa.String(100), nullable=False),
        sa.Column('artifact_uri', sa.Text, nullable=False),
        sa.Column('size_bytes', sa.BigInteger),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.func.now()),
        sa.Column('artifact_metadata', JSONB),
        sa.ForeignKeyConstraint(['run_id'], ['runs.run_id'], ondelete='CASCADE')
    )
    
    op.create_index('idx_artifacts_run_id', 'artifacts', ['run_id'])

    # Create datasets table
    op.create_table(
        'datasets',
        sa.Column('dataset_id', UUID(as_uuid=True), primary_key=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('source', sa.String(50), nullable=False),
        sa.Column('uri', sa.Text, nullable=False),
        sa.Column('license', sa.String(100)),
        sa.Column('n_rows', sa.Integer),
        sa.Column('n_features', sa.Integer),
        sa.Column('quality_score', sa.Float),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.func.now()),
        sa.Column('dataset_metadata', JSONB)
    )
    
    op.create_index('idx_datasets_name', 'datasets', ['name'])

    # Create models table
    op.create_table(
        'models',
        sa.Column('model_id', UUID(as_uuid=True), primary_key=True),
        sa.Column('run_id', UUID(as_uuid=True), nullable=False),
        sa.Column('model_name', sa.String(255), nullable=False),
        sa.Column('model_type', sa.String(100), nullable=False),
        sa.Column('model_uri', sa.Text, nullable=False),
        sa.Column('metrics', JSONB),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.func.now()),
        sa.Column('deployed', sa.Boolean, default=False),
        sa.Column('deployment_url', sa.Text),
        sa.ForeignKeyConstraint(['run_id'], ['runs.run_id'], ondelete='CASCADE')
    )
    
    op.create_index('idx_models_run_id', 'models', ['run_id'])

    # Create deployments table
    op.create_table(
        'deployments',
        sa.Column('deployment_id', UUID(as_uuid=True), primary_key=True),
        sa.Column('model_id', UUID(as_uuid=True), nullable=False),
        sa.Column('endpoint_url', sa.Text, nullable=False),
        sa.Column('platform', sa.String(50)),
        sa.Column('status', sa.String(50)),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.func.now()),
        sa.Column('last_health_check', sa.TIMESTAMP),
        sa.Column('deployment_metadata', JSONB),
        sa.ForeignKeyConstraint(['model_id'], ['models.model_id'], ondelete='CASCADE')
    )
    
    op.create_index('idx_deployments_model_id', 'deployments', ['model_id'])

    # Create agent_logs table
    op.create_table(
        'agent_logs',
        sa.Column('log_id', UUID(as_uuid=True), primary_key=True),
        sa.Column('run_id', UUID(as_uuid=True), nullable=False),
        sa.Column('agent_name', sa.String(100), nullable=False),
        sa.Column('log_level', sa.String(20), nullable=False),
        sa.Column('message', sa.Text),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.func.now()),
        sa.Column('log_metadata', JSONB),
        sa.ForeignKeyConstraint(['run_id'], ['runs.run_id'], ondelete='CASCADE')
    )
    
    op.create_index('idx_agent_logs_run_id', 'agent_logs', ['run_id'])
    op.create_index('idx_agent_logs_agent_name', 'agent_logs', ['agent_name'])
    op.create_index('idx_agent_logs_created_at', 'agent_logs', ['created_at'])


def downgrade() -> None:
    op.drop_table('agent_logs')
    op.drop_table('deployments')
    op.drop_table('models')
    op.drop_table('datasets')
    op.drop_table('artifacts')
    op.drop_table('runs')
