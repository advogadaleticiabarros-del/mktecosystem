import json
import logging
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.integrations.ai.base import AIClient
from app.integrations.search.busca_web import BuscaWeb
from app.models.content_piece import ContentPiece
from app.models.pauta import Pauta
from app.models.scheduled_post import ScheduledPost

logger = logging.getLogger(__name__)

ANALISE_PROMPT = """\
Você verifica se uma pauta/conteúdo jurídico continua atual, comparando o \
título com resultados de busca recentes.

TÍTULO/TEMA: {titulo}
ÁREA: {area}

RESULTADOS DE BUSCA:
{resultados}

Responda em JSON: {{"desatualizado": true/false, "alerta": "explicação curta \
em português, só se desatualizado=true, senão null"}}

Considere desatualizado apenas se os resultados indicarem claramente uma \
mudança de lei, decisão judicial definitiva, revogação ou fato novo que \
contradiz o tema. Não marque como desatualizado por falta de informação ou \
resultados genéricos/não relacionados.
"""


# Economia de buscas (04/12/2026): conferir todo dia todas as pautas sugeridas e peças não publicadas gastava ~1.000
# buscas por dia. Agora: o que vai ao ar nos próximos dias e as pautas aprovadas, cada uma no máximo 1 vez por semana.
JANELA_DIAS = 3
REVERIFICAR_DIAS = 7
LIMITE_POR_DIA = 20


async def pautas_para_verificar(db: AsyncSession, hoje: date, agora: datetime, limite: int = LIMITE_POR_DIA) -> list[Pauta]:
    perto = (select(ContentPiece.pauta_id)
             .join(ScheduledPost, ScheduledPost.content_piece_id == ContentPiece.id)
             .where(ScheduledPost.data_agendada >= hoje,
                    ScheduledPost.data_agendada <= hoje + timedelta(days=JANELA_DIAS),
                    ScheduledPost.status != "publicado"))
    corte = agora - timedelta(days=REVERIFICAR_DIAS)
    consulta = (select(Pauta)
                .where(or_(Pauta.id.in_(perto), Pauta.status == "aprovada"),
                       or_(Pauta.verificado_em.is_(None), Pauta.verificado_em < corte))
                .order_by(Pauta.verificado_em.asc().nullsfirst())
                .limit(limite))
    return list((await db.execute(consulta)).scalars().all())


async def verificar_atualidade(
    titulo: str,
    area: str,
    ai_client: AIClient,
    tavily_client: BuscaWeb,  # TavilyClient ou a busca com reserva (criar_busca_web)
) -> tuple[str | None, datetime]:
    """Busca o tema na web e usa IA pra avaliar se o conteúdo pode estar
    desatualizado. Retorna (texto_do_alerta_ou_none, quando_verificou).

    Nunca levanta exceção pra quem chama — falha de busca/IA não deve
    travar criação/aprovação de pauta, só faz a verificação ficar pra depois.
    """
    verificado_em = datetime.now(timezone.utc)
    try:
        resultados = await tavily_client.search(f"{titulo} {area} 2026")
        if not resultados:
            return None, verificado_em

        resumo = "\n\n".join(
            f"- {r.get('title', '')}: {r.get('content', '')[:400]}" for r in resultados[:5]
        )
        prompt = ANALISE_PROMPT.format(titulo=titulo, area=area, resultados=resumo)
        analise = await ai_client.generate_json(prompt)
        if analise.get("desatualizado"):
            return analise.get("alerta"), verificado_em
        return None, verificado_em
    except (json.JSONDecodeError, KeyError) as exc:
        logger.warning("Verificação de atualidade: resposta inesperada da IA (%s).", exc)
        return None, verificado_em
    except Exception:
        logger.exception("Verificação de atualidade falhou para %r.", titulo)
        return None, verificado_em
