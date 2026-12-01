"""Dicas automáticas v1: a IA analisa os dados internos do tenant e recomenda.

V1 usa o que já existe no banco (agenda, produção, lições de edição, e-mail).
Quando as integrações externas chegarem (Instagram/GA4/GMB), os mesmos dados
entram neste resumo e as dicas ficam mais afiadas — a interface não muda.

Os números saem da AGENDA (scheduled_posts), não do status das peças: "aprovado"
numa peça quer dizer "na fila", então contar aprovado x publicado fazia a IA ver
gargalo onde só havia fila futura (dez/2026). Correções da cliente só entram se
foram feitas dentro da janela, para a IA não repetir pedido já atendido.
"""
import re
import uuid
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.integrations.ai.base import AIClient
from app.models.contact import Contact
from app.models.content_piece import ContentPiece
from app.models.email_campaign import EmailCampaign
from app.models.email_send import EmailSend
from app.models.marketing_memory import MarketingMemory
from app.models.pauta import Pauta
from app.models.scheduled_post import ScheduledPost

JANELA_DIAS = 28
DIAS_DE_FILA = 14  # horizonte para medir o ritmo já agendado
PENDENTES = ("planejado", "pronto")

INSIGHTS_PROMPT = """\
Você é estrategista de marketing de um escritório de advocacia (conformidade
OAB: nunca sugerir promessa de resultado nem captação ativa).

Dados das últimas 4 semanas da operação:
{dados}

Como ler os dados:
- "Fila futura" é conteúdo já aprovado e agendado para os próximos dias: NÃO é
  gargalo nem atraso. Só "Atrasadas" indica problema de publicação.
- O ritmo de publicação atual é decisão da cliente: não sugira publicar menos.
- Contatos aqui são a lista da newsletter; pedidos de atendimento vão para o CRM
  do escritório e não aparecem nestes números.
- As correções listadas são recentes; não trate pedidos antigos como pendentes.

Gere de 3 a 5 dicas ACIONÁVEIS e específicas para melhorar o desempenho, em
ordem de impacto. Cada dica: uma frase de diagnóstico + uma ação concreta.
Não invente métricas que não estão nos dados. Se um dado estiver zerado,
a dica pode ser justamente ativar aquela frente.

Responda em JSON:
{{"dicas": [{{"titulo": "...", "diagnostico": "...", "acao": "..."}}]}}
"""

_DATA_DA_CORRECAO = re.compile(r'"em":\s*"(\d{4}-\d{2}-\d{2})')


def _correcao_recente(texto: str, desde: date) -> bool:
    """Correções sem data (formato antigo) ou anteriores à janela ficam de fora."""
    achado = _DATA_DA_CORRECAO.search(texto)
    return bool(achado) and date.fromisoformat(achado.group(1)) >= desde


async def _coletar_dados(db: AsyncSession, tenant_id: uuid.UUID) -> str:
    agora = datetime.now(timezone.utc)
    janela = agora - timedelta(days=JANELA_DIAS)
    hoje = agora.date()
    inicio = janela.date()

    async def _count(stmt) -> int:
        return (await db.execute(stmt)).scalar_one()

    async def _agrupado(stmt) -> list[tuple]:
        return list((await db.execute(stmt)).all())

    def _detalhe(linhas: list[tuple]) -> str:
        return ", ".join(f"{'/'.join(str(c) for c in chave)}: {total}" for *chave, total in linhas)

    agenda = select(func.count(ScheduledPost.id)).where(ScheduledPost.tenant_id == tenant_id)

    pautas = await _count(
        select(func.count(Pauta.id)).where(Pauta.tenant_id == tenant_id, Pauta.criado_em >= janela)
    )
    linhas = [f"- Pautas pesquisadas: {pautas}"]

    # Publicado de verdade, pela data da agenda (inclui blog, que não passa pelo Instagram).
    publicados = await _agrupado(
        select(ScheduledPost.canal, ScheduledPost.formato, func.count(ScheduledPost.id))
        .where(
            ScheduledPost.tenant_id == tenant_id,
            ScheduledPost.status == "publicado",
            ScheduledPost.data_agendada >= inicio,
            ScheduledPost.data_agendada <= hoje,
        )
        .group_by(ScheduledPost.canal, ScheduledPost.formato)
        .order_by(func.count(ScheduledPost.id).desc())
    )
    total_publicados = sum(n for *_, n in publicados)
    linha = f"- Publicadas de fato na janela: {total_publicados}"
    if publicados:
        linha += f" ({_detalhe(publicados)})"
    linhas.append(linha)

    fila = await _count(
        agenda.where(ScheduledPost.status.in_(PENDENTES), ScheduledPost.data_agendada >= hoje)
    )
    proximos = await _count(
        agenda.where(
            ScheduledPost.status.in_(PENDENTES),
            ScheduledPost.data_agendada > hoje,
            ScheduledPost.data_agendada <= hoje + timedelta(days=DIAS_DE_FILA),
        )
    )
    linhas.append(
        f"- Fila futura já agendada: {fila} (ritmo dos próximos {DIAS_DE_FILA} dias: "
        f"{proximos / DIAS_DE_FILA:.1f} por dia)"
    )

    atrasadas = await _agrupado(
        select(ScheduledPost.formato, func.count(ScheduledPost.id))
        .where(
            ScheduledPost.tenant_id == tenant_id,
            ScheduledPost.status.in_(PENDENTES),
            ScheduledPost.data_agendada < hoje,
        )
        .group_by(ScheduledPost.formato)
    )
    linha = f"- Atrasadas (data passou e não saíram): {sum(n for _, n in atrasadas)}"
    if atrasadas:
        linha += f" ({_detalhe(atrasadas)})"
    linhas.append(linha)

    rascunhos = await _count(
        select(func.count(ContentPiece.id)).where(
            ContentPiece.tenant_id == tenant_id,
            ContentPiece.status == "rascunho",
            ContentPiece.criado_em >= janela,
        )
    )
    linhas.append(f"- Peças em rascunho esperando revisão: {rascunhos}")

    contatos = await _count(
        select(func.count(Contact.id)).where(Contact.tenant_id == tenant_id, Contact.status == "ativo")
    )
    novos = await _count(
        select(func.count(Contact.id)).where(Contact.tenant_id == tenant_id, Contact.criado_em >= janela)
    )
    linhas.append(f"- Contatos ativos na lista da newsletter: {contatos} (novos na janela: {novos})")

    campanhas = dict(
        await _agrupado(
            select(EmailCampaign.status, func.count(EmailCampaign.id))
            .where(EmailCampaign.tenant_id == tenant_id, EmailCampaign.criado_em >= janela)
            .group_by(EmailCampaign.status)
        )
    )
    linhas.append(
        f"- Newsletters na janela: {campanhas.get('enviado', 0)} enviadas, "
        f"{campanhas.get('rascunho', 0)} em rascunho esperando aprovação"
    )

    emails = await _count(
        select(func.count(EmailSend.id)).where(
            EmailSend.tenant_id == tenant_id,
            EmailSend.status == "enviado",
            EmailSend.criado_em >= janela,
        )
    )
    linhas.append(f"- E-mails entregues na janela: {emails}")

    # marketing_memory não tem data própria; a data da correção vem no texto ("em": ...).
    candidatas = (
        (
            await db.execute(
                select(MarketingMemory.aprendizado)
                .join(ContentPiece, ContentPiece.id == MarketingMemory.content_piece_id)
                .where(
                    MarketingMemory.tenant_id == tenant_id,
                    MarketingMemory.aprendizado.is_not(None),
                )
                .order_by(ContentPiece.criado_em.desc())
                .limit(50)
            )
        )
        .scalars()
        .all()
    )
    licoes = [t for t in candidatas if _correcao_recente(t, inicio)][:3]
    if licoes:
        linhas.append("- Correções recentes feitas pela cliente nos conteúdos gerados:")
        linhas.extend(f"  * {licao[:200]}" for licao in licoes)

    return "\n".join(linhas)


async def gerar_insights(db: AsyncSession, tenant_id: uuid.UUID, ai: AIClient) -> list[dict]:
    dados = await _coletar_dados(db, tenant_id)
    resultado = await ai.generate_json(INSIGHTS_PROMPT.format(dados=dados))
    dicas = resultado.get("dicas", [])
    return [
        {
            "titulo": str(d.get("titulo", "")),
            "diagnostico": str(d.get("diagnostico", "")),
            "acao": str(d.get("acao", "")),
        }
        for d in dicas
        if d.get("titulo")
    ]
