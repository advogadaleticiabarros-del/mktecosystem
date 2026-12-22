"""roteiros e copys de Reels de cada conta

Revision ID: b7d9f1a3c5e8
Revises: a5c7e9b1d3f6
Create Date: 2026-12-22 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


revision = 'b7d9f1a3c5e8'
down_revision = 'a5c7e9b1d3f6'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'roteiros',
        sa.Column('id', sa.Uuid(), primary_key=True),
        sa.Column('tenant_id', sa.Uuid(), sa.ForeignKey('tenants.id'), nullable=False),
        sa.Column('codigo', sa.String(80), nullable=False),
        sa.Column('data', sa.Date(), nullable=False),
        sa.Column('status', sa.String(20), nullable=False),
        sa.Column('ficha', sa.JSON(), nullable=False),
        sa.Column('criado_em', sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint('tenant_id', 'codigo', name='uq_roteiros_tenant_codigo'),
    )
    op.create_index('ix_roteiros_tenant_id', 'roteiros', ['tenant_id'])


def downgrade() -> None:
    op.drop_index('ix_roteiros_tenant_id', table_name='roteiros')
    op.drop_table('roteiros')
