"""Marca do cliente: voz, identidade visual, chamadas, regras e canais (TenantConfig).

Quem escreve é o Claude do projeto de cada cliente, pelo MCP do Orbit, com o login daquele cliente (pedido da Jessica,
02/12/2026: "cada um tem um projeto próprio no Claude"). Cada login só lê e grava a própria marca; a administradora
grava na do cliente escolhido no seletor.

Interface:
    GET /marca  → {"cliente": {...}, "voz": {...}, "identidade_visual": {...}, "ctas": {...}, ...}
    PUT /marca  → corpo com qualquer uma das seções; cada chave enviada substitui a mesma chave da seção
                  (as outras chaves da seção ficam como estão). Chave com valor null é apagada.
"""
from typing import Annotated, Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.db import get_db
from app.models.tenant import Tenant, TenantConfig
from app.models.user import User

router = APIRouter(prefix="/marca", tags=["marca"])
Banco = Annotated[AsyncSession, Depends(get_db)]
Usuario = Annotated[User, Depends(get_current_user)]

SECOES = ("voz", "identidade_visual", "ctas", "regras_compliance", "canais")


class MarcaIn(BaseModel):
    voz: dict[str, Any] | None = None
    identidade_visual: dict[str, Any] | None = None
    ctas: dict[str, Any] | None = None
    regras_compliance: dict[str, Any] | None = None
    canais: dict[str, Any] | None = None


def _saida(tenant: Tenant, cfg: TenantConfig) -> dict:
    return {"cliente": {"nome": tenant.nome, "slug": tenant.slug, "nicho": tenant.nicho, "ativo": tenant.ativo},
            **{s: getattr(cfg, s) or {} for s in SECOES}}


async def _carregar(db: AsyncSession, tenant_id) -> tuple[Tenant, TenantConfig]:
    tenant = (await db.execute(select(Tenant).where(Tenant.id == tenant_id))).scalar_one()
    cfg = (await db.execute(select(TenantConfig).where(TenantConfig.tenant_id == tenant_id))).scalar_one_or_none()
    if cfg is None:
        cfg = TenantConfig(tenant_id=tenant_id, voz={}, identidade_visual={}, ctas={}, regras_compliance={}, canais={})
        db.add(cfg)
    return tenant, cfg


@router.get("")
async def ver_marca(db: Banco, user: Usuario) -> dict:
    return _saida(*await _carregar(db, user.tenant_id))


@router.put("")
async def salvar_marca(payload: MarcaIn, db: Banco, user: Usuario) -> dict:
    tenant, cfg = await _carregar(db, user.tenant_id)
    for secao in SECOES:
        novo = getattr(payload, secao)
        if novo is None:
            continue
        atual = dict(getattr(cfg, secao) or {})
        for chave, valor in novo.items():
            if valor is None:
                atual.pop(chave, None)
            else:
                atual[chave] = valor
        setattr(cfg, secao, atual)  # dicionário novo: o SQLAlchemy percebe a mudança no JSON
    await db.commit()
    return _saida(tenant, cfg)
