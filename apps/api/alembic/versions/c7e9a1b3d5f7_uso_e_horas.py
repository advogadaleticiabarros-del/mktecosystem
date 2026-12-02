"""uso do Orbit por cliente (atividades) e horas lançadas

Revision ID: c7e9a1b3d5f7
Revises: b4d6f8a0c2e4
Create Date: 2026-12-02 19:30:00.000000

"""
from alembic import op
import sqlalchemy as sa


revision = 'c7e9a1b3d5f7'
down_revision = 'b4d6f8a0c2e4'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'atividades',
        sa.Column('id', sa.Uuid(), primary_key=True),
        sa.Column('user_id', sa.Uuid(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('tenant_id', sa.Uuid(), sa.ForeignKey('tenants.id'), nullable=False),
        sa.Column('janela', sa.DateTime(timezone=True), nullable=False),
        sa.Column('canal', sa.String(10), nullable=False),
        sa.UniqueConstraint('user_id', 'tenant_id', 'janela', name='uq_atividades_user_tenant_janela'),
    )
    op.create_index('ix_atividades_user_id', 'atividades', ['user_id'])
    op.create_index('ix_atividades_tenant_id', 'atividades', ['tenant_id'])
    op.create_index('ix_atividades_janela', 'atividades', ['janela'])
    op.create_table(
        'horas_lancadas',
        sa.Column('id', sa.Uuid(), primary_key=True),
        sa.Column('tenant_id', sa.Uuid(), sa.ForeignKey('tenants.id'), nullable=False),
        sa.Column('data', sa.Date(), nullable=False),
        sa.Column('minutos', sa.Integer(), nullable=False),
        sa.Column('descricao', sa.String(300), nullable=False),
        sa.Column('quem', sa.String(200), nullable=False),
        sa.Column('criado_em', sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index('ix_horas_lancadas_tenant_id', 'horas_lancadas', ['tenant_id'])
    op.create_index('ix_horas_lancadas_data', 'horas_lancadas', ['data'])


def downgrade() -> None:
    op.drop_table('horas_lancadas')
    op.drop_table('atividades')
