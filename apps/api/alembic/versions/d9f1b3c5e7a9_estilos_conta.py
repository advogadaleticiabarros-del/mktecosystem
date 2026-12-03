"""modelos de arte de cada conta (estilos_conta)

Revision ID: d9f1b3c5e7a9
Revises: c7e9a1b3d5f7
Create Date: 2026-12-03 13:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


revision = 'd9f1b3c5e7a9'
down_revision = 'c7e9a1b3d5f7'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'estilos_conta',
        sa.Column('id', sa.Uuid(), primary_key=True),
        sa.Column('tenant_id', sa.Uuid(), sa.ForeignKey('tenants.id'), nullable=False),
        sa.Column('estilo_id', sa.String(60), nullable=False),
        sa.Column('definicao', sa.JSON(), nullable=False),
        sa.Column('html', sa.Text(), nullable=False),
        sa.Column('atualizado_em', sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint('tenant_id', 'estilo_id', name='uq_estilos_conta_tenant_estilo'),
    )
    op.create_index('ix_estilos_conta_tenant_id', 'estilos_conta', ['tenant_id'])


def downgrade() -> None:
    op.drop_table('estilos_conta')
