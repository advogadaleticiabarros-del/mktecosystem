"""aniversariantes de cada conta

Revision ID: e1a3c5b7d9f2
Revises: d9f1b3c5e7a9
Create Date: 2026-12-09 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


revision = 'e1a3c5b7d9f2'
down_revision = 'd9f1b3c5e7a9'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'aniversariantes',
        sa.Column('id', sa.Uuid(), primary_key=True),
        sa.Column('tenant_id', sa.Uuid(), sa.ForeignKey('tenants.id'), nullable=False),
        sa.Column('nome', sa.String(200), nullable=False),
        sa.Column('categoria', sa.String(20), nullable=False, server_default='outro'),
        sa.Column('dia', sa.SmallInteger(), nullable=False),
        sa.Column('mes', sa.SmallInteger(), nullable=False),
        sa.Column('ano', sa.Integer(), nullable=True),
        sa.Column('telefone', sa.String(40), nullable=False, server_default=''),
        sa.Column('email', sa.String(320), nullable=False, server_default=''),
        sa.Column('observacao', sa.String(500), nullable=False, server_default=''),
        sa.Column('criado_em', sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index('ix_aniversariantes_tenant_id', 'aniversariantes', ['tenant_id'])


def downgrade() -> None:
    op.drop_table('aniversariantes')
