"""inspirações (estilos de vídeo) de cada conta

Revision ID: f3b5d7e9a1c4
Revises: e1a3c5b7d9f2
Create Date: 2026-12-14 17:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


revision = 'f3b5d7e9a1c4'
down_revision = 'e1a3c5b7d9f2'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'inspiracoes',
        sa.Column('id', sa.Uuid(), primary_key=True),
        sa.Column('tenant_id', sa.Uuid(), sa.ForeignKey('tenants.id'), nullable=False),
        sa.Column('codigo', sa.String(60), nullable=False),
        sa.Column('ficha', sa.JSON(), nullable=False),
        sa.Column('previa', sa.LargeBinary(), nullable=True),
        sa.Column('criado_em', sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint('tenant_id', 'codigo', name='uq_inspiracoes_tenant_codigo'),
    )


def downgrade() -> None:
    op.drop_table('inspiracoes')
