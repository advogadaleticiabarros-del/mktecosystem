"""Aniversariante de UMA conta (cliente): pessoa da equipe, cliente, parceiro ou empresa (data de fundação).
Dado pessoal: fica só no banco, separado por `tenant_id`, nunca no repositório nem na marca."""
import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, SmallInteger, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Aniversariante(Base):
    __tablename__ = "aniversariantes"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), index=True)
    nome: Mapped[str] = mapped_column(String(200))
    categoria: Mapped[str] = mapped_column(String(20), default="outro")
    dia: Mapped[int] = mapped_column(SmallInteger)
    mes: Mapped[int] = mapped_column(SmallInteger)
    ano: Mapped[int | None] = mapped_column(Integer, nullable=True)
    telefone: Mapped[str] = mapped_column(String(40), default="")
    email: Mapped[str] = mapped_column(String(320), default="")
    observacao: Mapped[str] = mapped_column(String(500), default="")
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
