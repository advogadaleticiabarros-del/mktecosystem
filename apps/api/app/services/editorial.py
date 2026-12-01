"""Editorial do Instagram para escolher a data de uma peça (pedido de 01/12/2026: "quero poder saber como está o
editorial antes de programar, para que eu escolha as datas").

Interface:
    dias = await editorial(db, tenant_id, inicio, n_dias, grade)   # cada dia: previsto na grade semanal + o que já está lá
    r = await programar(db, peca, dia, hora, se_ocupado=None)     # põe a peça na data (antes ou depois de aprovar)
    guardadas = await sem_data(db, tenant_id)                     # peças tiradas do lugar, esperando data nova

Dia ocupado (decisão da Jessica, 01/12/2026: "você decide na hora"): sem `se_ocupado`, `programar` não mexe em nada e
levanta `DataOcupada` com a peça que está lá. "substituir" põe a nova no lugar e guarda a antiga sem data (continua
aprovada, com `corpo.sem_data`; nada é apagado: regra "material pronto nunca some"). "junto" publica as duas no mesmo
dia, em horários diferentes.
Só o post do feed ocupa o dia: Reels, Stories e Trial Reels têm horário próprio (ver `agenda.py`).
Peça ainda não aprovada fica com `corpo.programacao`, que a aprovação (`agendar_conteudo_aprovado`) usa.
"""
import re
import uuid
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.content_piece import ContentPiece
from app.models.scheduled_post import ScheduledPost
from app.services.agenda import agendar_conteudo_aprovado
from app.services.agendamento_horario import FUSO_PADRAO

SEMANA = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]
FORA_DO_FEED = ("story", "trial", "reels")  # não ocupam a vaga do post do dia
_HORA = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


class DataInvalida(ValueError):
    """Data ou horário que não dá para usar; a mensagem vai para a tela como está."""


class DataOcupada(Exception):
    """O dia já tem post do feed; `ocupante` diz qual, para a pessoa decidir."""

    def __init__(self, ocupante: dict) -> None:
        super().__init__(f"Já tem post em {ocupante['data']} às {ocupante['hora']}: {ocupante['titulo']}")
        self.ocupante = ocupante


def miniatura(corpo: dict | None) -> str:
    corpo = corpo or {}
    for chave in ("imagens", "imagem", "imagem_capa", "capa"):
        valor = corpo.get(chave)
        if isinstance(valor, list) and valor:
            return str(valor[0])
        if isinstance(valor, str) and valor:
            return valor
    return ""


def _post(sp: ScheduledPost, peca: ContentPiece | None) -> dict:
    return {"id": str(sp.id), "piece_id": str(sp.content_piece_id) if sp.content_piece_id else None,
            "data": sp.data_agendada.isoformat(), "hora": sp.horario, "formato": sp.formato, "titulo": sp.titulo,
            "status": sp.status, "imagem": miniatura(peca.corpo if peca else None)}


def _do_feed(sp: ScheduledPost) -> bool:
    return sp.formato not in FORA_DO_FEED


async def editorial(db: AsyncSession, tenant_id: uuid.UUID, inicio: date, n_dias: int,
                    grade: dict | None = None) -> list[dict]:
    fim = inicio + timedelta(days=n_dias - 1)
    linhas = (await db.execute(
        select(ScheduledPost, ContentPiece)
        .outerjoin(ContentPiece, ContentPiece.id == ScheduledPost.content_piece_id)
        .where(ScheduledPost.tenant_id == tenant_id, ScheduledPost.canal == "instagram",
               ScheduledPost.data_agendada >= inicio, ScheduledPost.data_agendada <= fim)
        .order_by(ScheduledPost.data_agendada, ScheduledPost.horario)
    )).all()
    por_dia: dict[date, list] = defaultdict(list)
    for sp, peca in linhas:
        por_dia[sp.data_agendada].append((sp, peca))
    dias = []
    for i in range(n_dias):
        d = inicio + timedelta(days=i)
        semana = SEMANA[d.weekday()]
        dias.append({"data": d.isoformat(), "semana": semana, "previsto": (grade or {}).get(semana, {}),
                     "posts": [_post(sp, p) for sp, p in por_dia[d]],
                     "feed_livre": not any(_do_feed(sp) for sp, _ in por_dia[d])})
    return dias


async def _agendamento(db: AsyncSession, peca_id: uuid.UUID) -> ScheduledPost | None:
    return (await db.execute(select(ScheduledPost).where(ScheduledPost.content_piece_id == peca_id))).scalar_one_or_none()


async def _guardar_sem_data(db: AsyncSession, sp: ScheduledPost, agora: datetime) -> None:
    if sp.status == "publicado":
        raise DataInvalida("Nesse dia já saiu um post. Para usar o dia, escolha publicar junto, em outro horário.")
    peca = await db.get(ContentPiece, sp.content_piece_id) if sp.content_piece_id else None
    if peca is None:
        raise DataInvalida("Nesse dia há um item do calendário sem peça. Ajuste no Calendário ou publique junto.")
    corpo = {k: v for k, v in (peca.corpo or {}).items() if k != "programacao"}
    corpo["sem_data"] = {"era": sp.data_agendada.isoformat(), "hora": sp.horario, "em": agora.isoformat()}
    peca.corpo = corpo
    await db.delete(sp)


async def programar(db: AsyncSession, peca: ContentPiece, dia: date, hora: str, se_ocupado: str | None = None,
                    agora: datetime | None = None) -> dict:
    if not _HORA.match(hora or ""):
        raise DataInvalida("Horário inválido. Use HH:MM, por exemplo 12:00.")
    if se_ocupado not in (None, "substituir", "junto"):
        raise DataInvalida("Escolha entre colocar no lugar ou publicar junto.")
    agora = agora or datetime.now(timezone.utc)
    local = agora.astimezone(FUSO_PADRAO)
    if (dia, hora) <= (local.date(), local.strftime("%H:%M")):
        raise DataInvalida("Escolha uma data e um horário que ainda não passaram.")
    proprio = await _agendamento(db, peca.id)
    if peca.status == "publicado" or (proprio and proprio.status == "publicado"):
        raise DataInvalida("Esta peça já foi publicada.")

    do_dia = (await db.execute(select(ScheduledPost).where(
        ScheduledPost.tenant_id == peca.tenant_id, ScheduledPost.canal == "instagram",
        ScheduledPost.data_agendada == dia))).scalars().all()
    ocupantes = [sp for sp in do_dia if _do_feed(sp) and sp.content_piece_id != peca.id]
    guardadas = []
    if ocupantes:
        if se_ocupado is None:
            primeiro = ocupantes[0]
            ocupante_peca = await db.get(ContentPiece, primeiro.content_piece_id) if primeiro.content_piece_id else None
            raise DataOcupada(_post(primeiro, ocupante_peca))
        if se_ocupado == "junto":
            if any(sp.horario == hora for sp in ocupantes):
                raise DataInvalida("Já tem post nesse horário. Escolha outro horário para publicar junto.")
        else:
            for sp in ocupantes:
                await _guardar_sem_data(db, sp, agora)
                guardadas.append(sp.titulo)

    corpo = {k: v for k, v in (peca.corpo or {}).items() if k != "sem_data"}
    corpo["programacao"] = {"data": dia.isoformat(), "hora": hora}
    peca.corpo = corpo
    if proprio is not None:
        proprio.data_agendada, proprio.horario = dia, hora
    elif peca.status == "aprovado":  # guardada sem data: já está aprovada, volta direto para a agenda
        await agendar_conteudo_aprovado(db, peca)
    await db.flush()
    return {"data": dia.isoformat(), "hora": hora, "agendada": peca.status == "aprovado", "guardadas": guardadas}


async def sem_data(db: AsyncSession, tenant_id: uuid.UUID) -> list[dict]:
    """Peças aprovadas tiradas do lugar por outra, esperando uma data nova."""
    com_agenda = select(ScheduledPost.content_piece_id).where(ScheduledPost.content_piece_id.is_not(None))
    pecas = (await db.execute(select(ContentPiece).where(
        ContentPiece.tenant_id == tenant_id, ContentPiece.status == "aprovado",
        ContentPiece.id.not_in(com_agenda)))).scalars().all()
    return [{"id": str(p.id), "tipo": p.tipo, "imagem": miniatura(p.corpo), "era": p.corpo["sem_data"].get("era"),
             "titulo": (p.corpo.get("texto_overlay") or p.corpo.get("legenda") or p.tipo)[:90]}
            for p in pecas if (p.corpo or {}).get("sem_data")]
