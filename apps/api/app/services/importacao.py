"""Importação de peças feitas fora do Orbit (03/12/2026). Serve para qualquer cliente que chega com material pronto do próprio projeto.

Interface:
    r = await importar_peca(db, tenant_id, dados)   # dados: PecaImportada (abaixo); r = {"id", "acao": "criada"|"atualizada"}

- Idempotente: `origem_id` identifica a peça no projeto de origem. Importar de novo a mesma peça atualiza a que está
  no Orbit (textos, mídia, situação), nunca duplica. A mídia trocada fica em `versoes_anteriores` (regra "material
  pronto nunca some", ver models/content_piece.py).
- Situação:
  - "publicado": peça publicada, com o agendamento como "publicado" (link e id do Instagram guardados);
  - "agendado": peça aprovada na agenda. O agendamento fica "planejado" (quem publica é o publicador do projeto de
    origem) até o cliente passar a publicação para o Orbit (`canais.publicacao_pelo_orbit`); daí em diante fica
    "pronto" e o Orbit publica, menos as peças de publicação manual e as de horário já passado. O que o Orbit já
    publicou nunca volta para a fila ao importar de novo;
  - "sem_data": peça aprovada guardada, sem data;
  - "para_aprovar": criação feita fora do Orbit que ainda espera decisão. Entra em "Para aprovar" (status
    "rascunho", sem agendamento; a data, se vier, fica como data combinada). Aprovada no Orbit, é agendada nessa data
    e hora (services/agenda.py). Importar de novo nunca desfaz a decisão tomada no Orbit (aprovada, publicada ou
    reprovada fica como está, `acao: "mantida"`); com alteração pedida, volta para "Para aprovar" quando o projeto de
    origem manda a peça refeita.
- Pauta e peça ganham `criado_em` na data da peça, para o volume do mês (painel da administradora) cair no mês certo.
"""
import uuid
from datetime import date, datetime, time, timedelta, timezone
from typing import Literal

from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.content_piece import ContentPiece
from app.models.pauta import Pauta
from app.models.scheduled_post import ScheduledPost
from app.models.tenant import TenantConfig
from app.services.agenda import FORMATO_POR_TIPO

ORIGEM = "importado"
BRASILIA = timezone(timedelta(hours=-3))
TIPOS = ("carrossel", "estatico", "frase", "pergunta", "reels", "stories")


class PecaImportada(BaseModel):
    origem_id: str = Field(min_length=1, max_length=200)
    tipo: Literal["carrossel", "estatico", "frase", "pergunta", "reels", "stories"]
    titulo: str = Field(min_length=1, max_length=300)
    situacao: Literal["publicado", "agendado", "sem_data", "para_aprovar"]
    data: date | None = None
    hora: str = Field(default="12:00", pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    legenda: str = ""
    primeiro_comentario: str = ""
    alt: str = ""
    imagens: list[str] = []
    video: str | None = None
    capa: str | None = None
    area: str = ""
    link_publicado: str | None = None
    media_id: str | None = None
    publicacao_manual: bool = False  # a Jessica publica à mão (figurinha, enquete, música)
    de: str = Field(default="", max_length=200)  # de onde veio (ex.: "projeto do cliente, arquivo de origem")


class ImportacaoInvalida(ValueError):
    """Dados que não fecham; a mensagem vai para quem importou."""


def _quando(d: PecaImportada) -> datetime:
    dia = d.data or date.today()
    h, m = map(int, d.hora.split(":"))
    return datetime.combine(dia, time(h, m), BRASILIA).astimezone(timezone.utc)


def _corpo(d: PecaImportada, antigo: dict | None) -> dict:
    corpo = {k: v for k, v in (antigo or {}).items() if k in GUARDADOS}
    corpo.update({
        "titulo": d.titulo, "legenda": d.legenda, "primeiro_comentario": d.primeiro_comentario, "alt": d.alt,
        "textos": {"alt": d.alt},
        "importado": {"origem_id": d.origem_id, "de": d.de, "link": d.link_publicado, "media_id": d.media_id,
                      "publicacao_manual": d.publicacao_manual},
    })
    if d.imagens:
        corpo["imagens"] = d.imagens
    if d.video:
        corpo["video"] = d.video
    if d.capa:
        corpo["imagem_capa"] = d.capa
    if d.situacao == "sem_data":
        corpo["reserva"] = {"motivo": "veio sem data do projeto de origem"}
    elif d.data is not None:
        corpo["programacao"] = {"data": d.data.isoformat(), "hora": d.hora}
    return corpo


GUARDADOS = ("versoes_anteriores", "pedido_alteracao", "reprovacao")  # histórico do Orbit, que o projeto não conhece
DECIDIDAS = ("aprovado", "publicado", "rejeitado")
CAMPOS_DA_PECA = ("titulo", "legenda", "primeiro_comentario", "alt", "imagens", "video", "imagem_capa", "programacao")


def _refeita(antes: dict, depois: dict) -> bool:
    return any((antes or {}).get(k) != depois.get(k) for k in CAMPOS_DA_PECA)


async def _para_aprovar(db: AsyncSession, tenant_id: uuid.UUID, pauta: Pauta, d: PecaImportada, acao: str) -> dict:
    peca = (await db.execute(select(ContentPiece).where(ContentPiece.pauta_id == pauta.id))).scalars().first()
    if peca is None:
        peca = ContentPiece(tenant_id=tenant_id, pauta_id=pauta.id, tipo=d.tipo, status="rascunho", versao=1,
                            corpo=_corpo(d, None), criado_em=_quando(d))
        db.add(peca)
    elif peca.status in DECIDIDAS:
        acao = "mantida"
    else:
        corpo = _corpo(d, peca.corpo)
        if peca.status != "ajuste" or _refeita(peca.corpo, corpo):
            peca.status = "rascunho"  # alteração pedida só volta para a fila quando chega refeita
        peca.tipo, peca.corpo = d.tipo, corpo
        # enquanto espera decisão, não fica na agenda (aprovar no Orbit agenda de novo, na data combinada)
        sp = (await db.execute(select(ScheduledPost).where(ScheduledPost.content_piece_id == peca.id))
              ).scalar_one_or_none()
        if sp is not None and sp.status != "publicado":
            await db.delete(sp)
    await db.commit()
    return {"id": str(peca.id), "acao": acao}


def _orbit_publica(d: PecaImportada, canais: dict) -> bool:
    """Fica "pronto" (o Orbit publica) só quando o cliente já passou a publicação para o Orbit
    (`canais.publicacao_pelo_orbit`), a peça não é das que a Jessica posta à mão e o horário ainda não chegou."""
    return (bool(canais.get("publicacao_pelo_orbit")) and not d.publicacao_manual
            and _quando(d) > datetime.now(timezone.utc))


async def importar_peca(db: AsyncSession, tenant_id: uuid.UUID, d: PecaImportada) -> dict:
    if d.situacao in ("publicado", "agendado") and d.data is None:
        raise ImportacaoInvalida(f"{d.origem_id}: peça {d.situacao} precisa de data.")
    if not d.imagens and not d.video:
        raise ImportacaoInvalida(f"{d.origem_id}: sem imagem nem vídeo.")

    cfg = (await db.execute(select(TenantConfig).where(TenantConfig.tenant_id == tenant_id))).scalar_one_or_none()
    canais = (cfg.canais if cfg else None) or {}
    pauta = (await db.execute(select(Pauta).where(
        Pauta.tenant_id == tenant_id, Pauta.origem == ORIGEM, Pauta.fonte == d.origem_id))).scalar_one_or_none()
    criado = _quando(d)
    acao = "atualizada"
    if pauta is None:
        acao = "criada"
        pauta = Pauta(tenant_id=tenant_id, titulo=d.titulo[:300], angulo="importado", area=d.area[:100] or "Geral",
                      origem=ORIGEM, fonte=d.origem_id, status="em_producao", criado_em=criado)
        db.add(pauta)
        await db.flush()
    else:
        pauta.titulo, pauta.area = d.titulo[:300], d.area[:100] or pauta.area

    if d.situacao == "para_aprovar":
        return await _para_aprovar(db, tenant_id, pauta, d, acao)

    peca = (await db.execute(select(ContentPiece).where(ContentPiece.pauta_id == pauta.id))).scalars().first()
    status_peca = "publicado" if d.situacao == "publicado" else "aprovado"
    if peca is None:
        peca = ContentPiece(tenant_id=tenant_id, pauta_id=pauta.id, tipo=d.tipo, status=status_peca, versao=1,
                            corpo=_corpo(d, None), criado_em=criado)
        db.add(peca)
        await db.flush()
    else:
        if peca.status == "publicado" and d.situacao != "publicado":
            status_peca = "publicado"  # publicada pelo Orbit
        peca.tipo, peca.status, peca.corpo = d.tipo, status_peca, _corpo(d, peca.corpo)

    sp = (await db.execute(select(ScheduledPost).where(ScheduledPost.content_piece_id == peca.id))).scalar_one_or_none()
    if d.situacao == "sem_data":
        if sp is not None and sp.status != "publicado":
            await db.delete(sp)
    else:
        if sp is None:
            sp = ScheduledPost(tenant_id=tenant_id, content_piece_id=peca.id, canal="instagram", tentativas=0)
            db.add(sp)
        if sp.status in ("publicado", "erro", "segurado") and d.situacao != "publicado":
            pass  # o Orbit já publicou (ou tentou): o projeto de origem não sabe disso, e importar de novo não mexe
        else:
            sp.titulo = d.titulo[:300]
            sp.formato = FORMATO_POR_TIPO.get(d.tipo, "post")
            sp.data_agendada, sp.horario = d.data, d.hora
        if sp.status in ("publicado", "erro", "segurado") and d.situacao != "publicado":
            pass
        elif d.situacao == "publicado":
            sp.status = "publicado"
            sp.platform_post_id = d.media_id
        else:
            sp.status = "pronto" if _orbit_publica(d, canais) else "planejado"
    await db.commit()
    return {"id": str(peca.id), "acao": acao}
