"""Voz ou efeito sonoro da biblioteca de UMA conta (cliente). O áudio fica no banco, como a prévia das Inspirações,
para tocar só com login."""
import uuid
from datetime import datetime, timezone

from sqlalchemy import JSON, DateTime, ForeignKey, LargeBinary, String, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Som(Base):
    __tablename__ = "sons"
    __table_args__ = (UniqueConstraint("tenant_id", "codigo", name="uq_sons_tenant_codigo"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"))
    codigo: Mapped[str] = mapped_column(String(80))
    ficha: Mapped[dict] = mapped_column(JSON)
    audio: Mapped[bytes | None] = mapped_column(LargeBinary, nullable=True, deferred=True)
    tipo_audio: Mapped[str] = mapped_column(String(20), default="")
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
