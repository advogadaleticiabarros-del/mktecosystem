"""Registro do tempo de uso do Orbit, por pessoa e por cliente.

Interface: `await registrar_uso(db, user_id, tenant_id, user_agent, agora=None)`, chamada a cada pedido
autenticado (core/deps.py). Marca a janela de 5 minutos em que o pedido caiu; a mesma janela não é gravada duas
vezes (memória do processo + chave única no banco). Pedido do Claude pelo MCP (User-Agent "orbit-mcp", ou httpx) conta como canal
"claude"; o resto, "painel". Nunca derruba o pedido: qualquer falha ao gravar é ignorada.

Horas ativas = janelas x 5 min. Mede o tempo com o Orbit em uso, não o trabalho feito fora dele (esse vai em
horas lançadas, no painel da administradora).
"""
import logging
import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.uso import Atividade

JANELA_MIN = 5
_ja_gravadas: set[tuple] = set()
log = logging.getLogger(__name__)


def janela_de(momento: datetime) -> datetime:
    m = momento.astimezone(timezone.utc)
    return m.replace(minute=m.minute - m.minute % JANELA_MIN, second=0, microsecond=0)


def canal_de(user_agent: str | None) -> str:
    ua = (user_agent or "").lower()
    return "claude" if ("orbit-mcp" in ua or "httpx" in ua) else "painel"


async def registrar_uso(db: AsyncSession, user_id: uuid.UUID, tenant_id: uuid.UUID, user_agent: str | None,
                        agora: datetime | None = None) -> None:
    janela = janela_de(agora or datetime.now(timezone.utc))
    chave = (user_id, tenant_id, janela)
    if chave in _ja_gravadas:
        return
    try:
        existe = (await db.execute(select(Atividade.id).where(
            Atividade.user_id == user_id, Atividade.tenant_id == tenant_id, Atividade.janela == janela))).first()
        if existe is None:
            db.add(Atividade(user_id=user_id, tenant_id=tenant_id, janela=janela, canal=canal_de(user_agent)))
            await db.commit()
    except IntegrityError:
        await db.rollback()  # outro pedido simultâneo gravou a mesma janela
    except Exception:  # medir uso nunca pode derrubar o trabalho
        log.exception("Falha ao registrar uso")
        await db.rollback()
        return
    if len(_ja_gravadas) > 50_000:
        _ja_gravadas.clear()
    _ja_gravadas.add(chave)
