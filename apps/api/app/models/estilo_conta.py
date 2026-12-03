"""Modelo de arte que pertence a UMA conta (cliente). Os modelos do código (`app/criacao/catalogo`) são os da
advocacia; cada cliente de outro ramo guarda os seus aqui, gravados pelo projeto dele (regra da Jessica, 03/12/2026:
nada de um cliente no código ou no projeto de outro)."""
import uuid
from datetime import datetime, timezone

from sqlalchemy import JSON, DateTime, ForeignKey, String, Text, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class EstiloConta(Base):
    __tablename__ = "estilos_conta"
    __table_args__ = (UniqueConstraint("tenant_id", "estilo_id", name="uq_estilos_conta_tenant_estilo"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), index=True)
    estilo_id: Mapped[str] = mapped_column(String(60))
    definicao: Mapped[dict] = mapped_column(JSON, default=dict)
    html: Mapped[str] = mapped_column(Text)
    atualizado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
