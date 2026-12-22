"""Licença da Satelis Central (https://central.satelis.tech, produto "orbit-mkt"): a Central manda.

Cada cliente cadastrado lá (endereço = slug do tenant) recebe daqui o `ativo` e, se a Central bloquear, fica só
para consulta (gravações recusadas; a administradora continua livre). Cliente fora da Central não muda.
Sem SAAS_LICENCA_PRODUTO_CHAVE nada roda.
"""
import logging
import os
import uuid

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.tenant import Tenant

logger = logging.getLogger(__name__)

# shortcut: guardado na memória do processo; depois de reiniciar, vale a partir da primeira cópia (na subida).
# Se a Central estiver fora do ar nesse momento, o cliente bloqueado grava até ela voltar (o `ativo` continua desligado).
BLOQUEADOS: dict[uuid.UUID, str] = {}
LEITURA = {"GET", "HEAD", "OPTIONS"}


def estado_da_central(c: dict) -> tuple[bool, str | None]:
    """(ativo, aviso de bloqueio). Bloqueado/cancelado/teste vencido desligam o cliente."""
    ativo = c.get("situacao") not in ("bloqueado", "cancelado")
    bloqueio = None if c.get("pode_gravar") else (c.get("aviso") or "Assinatura suspensa. A Orbit está só para consulta.")
    return ativo, bloqueio


def bloqueio_de_gravacao(tenant_id: uuid.UUID, role: str, method: str) -> str | None:
    if role == "admin" or method.upper() in LEITURA:
        return None
    return BLOQUEADOS.get(tenant_id)


async def sincronizar(db: AsyncSession, env=os.environ, client: httpx.AsyncClient | None = None) -> dict:
    chave = env.get("SAAS_LICENCA_PRODUTO_CHAVE")
    if not chave:
        return {"central": "desligada"}
    base = (env.get("SAAS_LICENCA_URL") or "https://central.satelis.tech").rstrip("/")
    try:
        async with (client or httpx.AsyncClient(timeout=10)) as http:
            r = await http.post(f"{base}/api/licenca/produto", headers={"X-Licenca-Produto": chave, "X-Satelis": "1"})
        if r.status_code != 200:
            logger.error("licença Satelis: HTTP %s", r.status_code)
            return {"central": "erro", "status": r.status_code}
        clientes = r.json().get("clientes") or []
    except Exception as e:  # Central fora do ar: fica a última cópia
        logger.error("licença Satelis: sem resposta (%s)", e)
        return {"central": "erro"}
    por_slug = {c.get("endereco"): c for c in clientes if c.get("endereco")}
    tenants = (await db.execute(select(Tenant).where(Tenant.slug.in_(por_slug)))).scalars().all() if por_slug else []
    novos: dict[uuid.UUID, str] = {}
    for t in tenants:
        ativo, bloqueio = estado_da_central(por_slug[t.slug])
        t.ativo = ativo
        if bloqueio:
            novos[t.id] = bloqueio
    await db.commit()
    BLOQUEADOS.clear()
    BLOQUEADOS.update(novos)
    return {"central": "ok", "clientes": len(tenants), "bloqueados": len(novos)}
