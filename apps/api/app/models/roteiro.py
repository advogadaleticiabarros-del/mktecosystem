"""Roteiro de UM Reels do editorial de uma conta: roteiro (gancho, cenas, fechamento) e copy (legenda, primeiro
comentário). A data fica em coluna para ordenar e filtrar; o resto é a ficha, que a API valida."""
import uuid
from datetime import date, datetime, timezone

from sqlalchemy import JSON, Date, DateTime, ForeignKey, String, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Roteiro(Base):
    __tablename__ = "roteiros"
    __table_args__ = (UniqueConstraint("tenant_id", "codigo", name="uq_roteiros_tenant_codigo"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), index=True)
    codigo: Mapped[str] = mapped_column(String(80))
    data: Mapped[date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20), default="rascunho")
    ficha: Mapped[dict] = mapped_column(JSON)
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
