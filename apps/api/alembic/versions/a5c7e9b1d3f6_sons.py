"""vozes e efeitos sonoros de cada conta

Revision ID: a5c7e9b1d3f6
Revises: f3b5d7e9a1c4
Create Date: 2026-12-15 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


revision = 'a5c7e9b1d3f6'
down_revision = 'f3b5d7e9a1c4'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'sons',
        sa.Column('id', sa.Uuid(), primary_key=True),
        sa.Column('tenant_id', sa.Uuid(), sa.ForeignKey('tenants.id'), nullable=False),
        sa.Column('codigo', sa.String(80), nullable=False),
        sa.Column('ficha', sa.JSON(), nullable=False),
        sa.Column('audio', sa.LargeBinary(), nullable=True),
        sa.Column('tipo_audio', sa.String(20), nullable=False, server_default=''),
        sa.Column('criado_em', sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint('tenant_id', 'codigo', name='uq_sons_tenant_codigo'),
    )


def downgrade() -> None:
    op.drop_table('sons')
