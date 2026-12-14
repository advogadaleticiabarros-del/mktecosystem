"""Inspiração de UMA conta (cliente): estilo de vídeo de referência com nome, ficha e prévia curta.
A prévia fica no banco, e não em /media, porque /media abre sem login e os vídeos são de outros perfis."""
import uuid
from datetime import datetime, timezone

from sqlalchemy import JSON, DateTime, ForeignKey, LargeBinary, String, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Inspiracao(Base):
    __tablename__ = "inspiracoes"
    __table_args__ = (UniqueConstraint("tenant_id", "codigo", name="uq_inspiracoes_tenant_codigo"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"))
    codigo: Mapped[str] = mapped_column(String(60))
    ficha: Mapped[dict] = mapped_column(JSON)
    previa: Mapped[bytes | None] = mapped_column(LargeBinary, nullable=True, deferred=True)
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
