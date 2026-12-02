"""Uso do Orbit por cliente, para o painel da administradora (pedido da Jessica, 02/12/2026: "medir volume de
trabalho mensal, horas gastas").

- `Atividade`: um registro por pessoa, cliente e janela de 5 minutos em que houve algum pedido ao Orbit (painel ou
  Claude pelo MCP). Horas ativas = janelas x 5 min. Gravado em `app/services/uso.py`.
- `HorasLancadas`: horas de trabalho feitas fora do Orbit (reunião, gravação, edição), lançadas à mão pela
  administradora.
"""
import uuid
from datetime import date, datetime, timezone

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Atividade(Base):
    __tablename__ = "atividades"
    __table_args__ = (UniqueConstraint("user_id", "tenant_id", "janela", name="uq_atividades_user_tenant_janela"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), index=True)
    janela: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)  # início da janela de 5 min (UTC)
    canal: Mapped[str] = mapped_column(String(10))  # painel | claude


class HorasLancadas(Base):
    __tablename__ = "horas_lancadas"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), index=True)
    data: Mapped[date] = mapped_column(Date, index=True)
    minutos: Mapped[int] = mapped_column(Integer)
    descricao: Mapped[str] = mapped_column(String(300))
    quem: Mapped[str] = mapped_column(String(200))
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
