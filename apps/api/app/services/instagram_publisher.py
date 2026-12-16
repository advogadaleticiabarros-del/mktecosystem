"""Publica automaticamente no Instagram os agendamentos aprovados e prontos.

Nunca publica rascunho: verifica que o content_piece está aprovado antes de
renderizar/publicar. Sem conexão ativa do tenant, pula silenciosamente.

Formatos: carrossel e post de imagem única (frase, pergunta, estático). A
transformação peça → imagens + legenda fica em `midia_instagram`; peças sem
imagem própria (legenda solta, stories, reels) continuam como "pronto" para
publicação manual, sem gastar tentativas.

Depois de publicar, posta o primeiro comentário do próprio perfil quando a peça
traz um (regra de docs/MANUAL_CONTEUDO_REDES.md). Falha no comentário só gera
log: o post já está no ar e não pode ser republicado.
"""
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.crypto import decrypt_token
from app.integrations.social.instagram_api import InstagramAPI
from app.services.teste_reels import avaliar as avaliar_teste
from app.models.content_piece import ContentPiece
from app.models.scheduled_post import ScheduledPost
from app.models.social_connection import SocialConnection
from app.models.tenant import Tenant, TenantConfig
from app.services.agendamento_horario import horario_ja_chegou
from app.services.midia_instagram import PecaSemConteudo, Renderizador, montar_midia, publicavel

logger = logging.getLogger(__name__)
MEDIA_DIR = Path(__file__).parent.parent.parent / "media"
LIMITE_TENTATIVAS = 3


async def _agendamentos_prontos(db: AsyncSession) -> list[tuple[ScheduledPost, ContentPiece]]:
    agora = datetime.now(timezone.utc)
    resultado = await db.execute(
        select(ScheduledPost, ContentPiece)
        .join(ContentPiece, ContentPiece.id == ScheduledPost.content_piece_id)
        .where(
            ScheduledPost.canal == "instagram",
            ScheduledPost.formato.in_(["carrossel", "post", "reels", "trial", "story"]),
            ScheduledPost.status == "pronto",
            ScheduledPost.data_agendada <= agora.date(),
            ContentPiece.status == "aprovado",
        )
    )
    linhas = resultado.all()
    canais = {c.tenant_id: (c.canais or {}) for c in (await db.execute(select(TenantConfig).where(
        TenantConfig.tenant_id.in_({a.tenant_id for a, _ in linhas})))).scalars().all()} if linhas else {}
    return [
        (agendamento, piece)
        for agendamento, piece in linhas
        # conta que publica por fora e só quer métricas (ProSystem, 16/12/2026): Instagram conectado sem postar em dobro
        if canais.get(agendamento.tenant_id, {}).get("publicacao_pelo_orbit") is not False
        and (publicavel(piece.tipo) or _story_automatico(agendamento, piece, canais.get(agendamento.tenant_id, {})))
        and horario_ja_chegou(agendamento.data_agendada, agendamento.horario, agora)
    ]


def _story_automatico(agendamento: ScheduledPost, piece: ContentPiece, canais: dict) -> bool:
    """Stories só saem sozinhos para o cliente que pediu (`canais.stories_automaticos`, ligado por cliente)
    e com arte pronta importada. Para os outros, story "pronto" continua sendo postado à mão (figurinhas)."""
    return (agendamento.formato == "story" and piece.tipo == "stories" and bool(canais.get("stories_automaticos"))
            and bool((piece.corpo or {}).get("importado")))


def _local(canais: dict, nicho: str | None) -> str | None:
    """Local marcado nos posts: o do próprio cliente (`canais.instagram_location_id`). O valor global do servidor é o
    endereço do escritório da Dra. Letícia e só vale para a advocacia."""
    if canais.get("instagram_location_id"):
        return str(canais["instagram_location_id"])
    return (settings.INSTAGRAM_LOCATION_ID or None) if nicho == "juridico" else None


async def _conexao_ativa(db: AsyncSession, tenant_id: uuid.UUID) -> SocialConnection | None:
    resultado = await db.execute(
        select(SocialConnection).where(
            SocialConnection.tenant_id == tenant_id,
            SocialConnection.plataforma == "instagram",
            SocialConnection.status == "ativo",
        )
    )
    return resultado.scalar_one_or_none()


async def publicar_agendamentos_prontos(
    db: AsyncSession, renderizador: Renderizador | None = None
) -> int:
    publicados = 0

    for agendamento, piece in await _agendamentos_prontos(db):
        conexao = await _conexao_ativa(db, agendamento.tenant_id)
        if conexao is None:
            logger.info("Tenant %s sem conexão Instagram ativa; pulando.", agendamento.tenant_id)
            continue

        tenant_config = (
            await db.execute(select(TenantConfig).where(TenantConfig.tenant_id == agendamento.tenant_id))
        ).scalar_one_or_none()
        identidade_visual = tenant_config.identidade_visual if tenant_config else {}
        api = InstagramAPI(page_token=decrypt_token(conexao.access_token_encrypted))

        try:
            teste = (piece.corpo or {}).get("depende_do_teste")
            if teste:  # Reels para seguidores que só sai se o Reels de teste foi bem (27/10/2026)
                veredito = await avaliar_teste(db, api, agendamento.tenant_id, teste)
                logger.info("Agendamento %s, teste %s: %s", agendamento.id, teste, veredito.motivo)
                if not veredito.liberado:
                    agendamento.status = "segurado"
                    await db.commit()
                    continue
            post_id, midia = await _enviar(db, api, conexao, agendamento, piece, identidade_visual, renderizador)
        except PecaSemConteudo:
            logger.warning("Agendamento %s sem conteúdo de imagem; marcado como erro.", agendamento.id)
            agendamento.status = "erro"
            await db.commit()
            continue
        except Exception:
            logger.exception("Falha ao publicar agendamento %s", agendamento.id)
            agendamento.tentativas += 1
            if agendamento.tentativas >= LIMITE_TENTATIVAS:
                agendamento.status = "erro"
            await db.commit()
            continue

        agendamento.status = "publicado"
        agendamento.platform_post_id = post_id
        piece.status = "publicado"  # conta como postada no Editorial
        await db.commit()
        publicados += 1

        await _comentar(api, post_id, midia)

    return publicados


async def _enviar(db: AsyncSession, api: InstagramAPI, conexao: SocialConnection, agendamento: ScheduledPost,
                  piece: ContentPiece, identidade_visual: dict, renderizador: Renderizador | None):
    """Monta a mídia da peça e manda para o Instagram. Devolve (id do post, mídia). Erros sobem para quem chamou."""
    midia = await montar_midia(
        piece,
        identidade_visual=identidade_visual,
        pasta=MEDIA_DIR,
        base_url=f"{settings.PUBLIC_API_URL}/media",
        prefixo=str(agendamento.id),
        renderizador=renderizador,
    )
    tenant_config = (
        await db.execute(select(TenantConfig).where(TenantConfig.tenant_id == agendamento.tenant_id))
    ).scalar_one_or_none()
    tenant = await db.get(Tenant, agendamento.tenant_id)
    local = _local((tenant_config.canais if tenant_config else None) or {}, tenant.nicho if tenant else None)
    if midia.story:
        ids = [await api.publicar_story(conexao.ig_user_id, url) for url in midia.imagens]
        post_id = ids[0]
    elif midia.video:
        post_id = await api.publicar_reels(conexao.ig_user_id, midia.video, legenda=midia.legenda,
                                           capa_ms=midia.capa_ms, location_id=local, trial=midia.trial,
                                           graduacao=midia.trial_graduacao, capa_url=midia.capa_url)
    elif len(midia.imagens) == 1:
        post_id = await api.publicar_imagem_unica(
            conexao.ig_user_id, midia.imagens[0], legenda=midia.legenda, location_id=local
        )
    else:
        post_id = await api.publicar_carrossel(
            conexao.ig_user_id, midia.imagens, legenda=midia.legenda, location_id=local
        )
    return post_id, midia


async def _comentar(api: InstagramAPI, post_id: str, midia) -> None:
    if midia.primeiro_comentario:
        try:
            await api.comentar(post_id, midia.primeiro_comentario)
        except Exception:
            logger.exception("Post %s publicado, mas o primeiro comentário falhou", post_id)


class NaoPublicou(Exception):
    """O "Postar agora" não conseguiu publicar; a mensagem vai para a tela como está."""


async def publicar_agora(db: AsyncSession, agendamento: ScheduledPost, piece: ContentPiece,
                         renderizador: Renderizador | None = None) -> str:
    """Publica a peça já, sem esperar o robô (botão "Postar agora" da Criação, pedido de 07/12/2026).
    Mesmo caminho do robô; quem chama cuida de tirar o agendamento da fila dele antes (status "publicando")."""
    if piece.status != "aprovado":
        raise NaoPublicou("Só sai peça aprovada.")
    conexao = await _conexao_ativa(db, agendamento.tenant_id)
    if conexao is None:
        raise NaoPublicou("O Instagram desta conta não está conectado. Conecte em Configurações e tente de novo.")
    tenant_config = (
        await db.execute(select(TenantConfig).where(TenantConfig.tenant_id == agendamento.tenant_id))
    ).scalar_one_or_none()
    api = InstagramAPI(page_token=decrypt_token(conexao.access_token_encrypted))
    try:
        post_id, midia = await _enviar(db, api, conexao, agendamento, piece,
                                       tenant_config.identidade_visual if tenant_config else {}, renderizador)
    except PecaSemConteudo as erro:
        raise NaoPublicou("A peça não tem arte para publicar.") from erro
    except Exception as erro:
        logger.exception("Postar agora: falha ao publicar a peça %s", piece.id)
        raise NaoPublicou("O Instagram não aceitou a publicação agora. Tente de novo em alguns minutos.") from erro
    agendamento.status = "publicado"
    agendamento.platform_post_id = post_id
    piece.status = "publicado"
    await db.commit()
    await _comentar(api, post_id, midia)
    return post_id
