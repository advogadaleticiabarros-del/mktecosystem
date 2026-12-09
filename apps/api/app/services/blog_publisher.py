"""Publica automaticamente no blog os agendamentos aprovados e prontos.

Nunca publica rascunho: verifica que o content_piece está aprovado antes de
renderizar/publicar. Faz upload do HTML do artigo, da capa, do índice
atualizado e do sitemap atualizado via SFTP.
"""
import logging
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.integrations.publish.sftp_client import SFTPClient
from app.integrations.publish.wordpress_client import publicar_no_wordpress
from app.models.content_piece import ContentPiece
from app.models.pauta import Pauta
from app.models.scheduled_post import ScheduledPost
from app.models.tenant import TenantConfig
from app.services.agendamento_horario import horario_ja_chegou, hoje_brasilia
from app.services.blog_index_editor import inserir_card, inserir_sitemap_entry
from app.services.blog_seo import aplicar_seo, capa_para_jpg, cards_do_indice, escolher_relacionados
from app.services.blog_slug import gerar_slug
from app.services.chaves_api import obter_chave
from app.services.site_descoberta import avisar_bing, avisar_indexnow, gerar_llms_txt
from app.services.render_artigo_blog import (
    estimar_tempo_leitura,
    renderizar_artigo_html,
    renderizar_capa_artigo,
    renderizar_jornal_html,
)

logger = logging.getLogger(__name__)
MEDIA_DIR = Path(__file__).parent.parent.parent / "media"
LIMITE_TENTATIVAS = 3
BLOG_BASE_URL = "https://advogadaleticiabarros.com.br/blog/"


async def _agendamentos_prontos(db: AsyncSession) -> list[ScheduledPost]:
    agora = datetime.now(timezone.utc)
    hoje = agora.date()
    resultado = await db.execute(
        select(ScheduledPost).where(
            ScheduledPost.canal == "blog",
            ScheduledPost.status == "pronto",
            ScheduledPost.data_agendada <= hoje,
        )
    )
    candidatos = resultado.scalars().all()
    return [
        agendamento
        for agendamento in candidatos
        if horario_ja_chegou(agendamento.data_agendada, agendamento.horario, agora)
    ]


async def publicar_agendamentos_prontos(db: AsyncSession) -> int:
    publicados = 0
    MEDIA_DIR.mkdir(exist_ok=True)

    for agendamento in await _agendamentos_prontos(db):
        piece = (
            await db.execute(
                select(ContentPiece).where(ContentPiece.id == agendamento.content_piece_id)
            )
        ).scalar_one_or_none()
        if piece is None or piece.status != "aprovado":
            continue

        pauta = (
            await db.execute(select(Pauta).where(Pauta.id == piece.pauta_id))
        ).scalar_one_or_none()
        categoria = pauta.area if pauta else "Direito"

        tenant_config = (
            await db.execute(select(TenantConfig).where(TenantConfig.tenant_id == agendamento.tenant_id))
        ).scalar_one_or_none()
        identidade_visual = tenant_config.identidade_visual if tenant_config else {}
        destino = _destino(tenant_config)
        if destino is None:
            # Cada cliente publica só no próprio blog: sem destino configurado, nada sai (nunca cai no SFTP de outro).
            logger.warning("Agendamento %s sem blog configurado para o cliente; não publicado", agendamento.id)
            continue
        if destino.get("tipo") == "wordpress":
            if await _publicar_wordpress(db, agendamento, piece, destino):
                publicados += 1
            continue

        sftp = SFTPClient(
            host=settings.BLOG_SFTP_HOST,
            port=settings.BLOG_SFTP_PORT,
            user=settings.BLOG_SFTP_USER,
            password=settings.BLOG_SFTP_PASSWORD,
        )

        try:
            if agendamento.formato == "newsletter":
                url_publicada = await _publicar_jornal(
                    sftp=sftp,
                    piece=piece,
                    agendamento=agendamento,
                    identidade_visual=identidade_visual,
                )
            else:
                url_publicada = await _publicar_artigo(
                    sftp=sftp,
                    piece=piece,
                    agendamento=agendamento,
                    categoria=categoria,
                    identidade_visual=identidade_visual,
                )
        except Exception:
            logger.exception("Falha ao publicar artigo do agendamento %s", agendamento.id)
            agendamento.tentativas += 1
            if agendamento.tentativas >= LIMITE_TENTATIVAS:
                agendamento.status = "erro"
            await db.commit()
            await sftp.close()
            continue

        await sftp.close()
        agendamento.status = "publicado"
        agendamento.platform_post_id = url_publicada
        piece.status = "publicado"  # conta como postada no Editorial
        await db.commit()
        publicados += 1
        chave_bing = await obter_chave(db, agendamento.tenant_id, "bing")
        if chave_bing:
            await avisar_bing(chave_bing, [url_publicada, BLOG_BASE_URL])

    return publicados


def _destino(tenant_config: TenantConfig | None) -> dict | None:
    """Para onde vai o blog deste cliente. `canais.blog_publicacao = {"tipo": "wordpress", "site": "https://..."}`;
    `canais.blog = true` é o blog estático por SFTP do servidor (o da Letícia, configurado no .env)."""
    canais = (tenant_config.canais if tenant_config else None) or {}
    if isinstance(canais.get("blog_publicacao"), dict):
        return canais["blog_publicacao"]
    if canais.get("blog") is True:
        return {"tipo": "sftp"}
    return None


async def _publicar_wordpress(db: AsyncSession, agendamento: ScheduledPost, piece: ContentPiece, destino: dict) -> bool:
    """O artigo vem pronto do projeto do cliente em `corpo.wordpress` (item do manifest + capa_url)."""
    site = destino["site"].rstrip("/")
    try:
        credencial = await obter_chave(db, agendamento.tenant_id, "wordpress")
        artigo = piece.corpo.get("wordpress")
        if not credencial or not artigo:
            raise ValueError("sem senha do WordPress ou sem o artigo pronto (corpo.wordpress)")
        url_publicada = await publicar_no_wordpress(site, credencial, artigo)
    except Exception:
        logger.exception("Falha ao publicar no WordPress o agendamento %s", agendamento.id)
        agendamento.tentativas += 1
        if agendamento.tentativas >= LIMITE_TENTATIVAS:
            agendamento.status = "erro"
        await db.commit()
        return False
    agendamento.status = "publicado"
    agendamento.platform_post_id = url_publicada
    piece.status = "publicado"
    await db.commit()
    chave_bing = await obter_chave(db, agendamento.tenant_id, "bing")
    if chave_bing:
        await avisar_bing(chave_bing, [url_publicada, f"{site}/blog/"], site=site)
    return True


async def _publicar_artigo(
    *, sftp: SFTPClient, piece: ContentPiece, agendamento: ScheduledPost, categoria: str,
    identidade_visual: dict,
) -> str:
    titulo = piece.corpo["titulo"]
    slug = piece.corpo.get("slug") or gerar_slug(titulo) or "artigo"
    categoria_slug = gerar_slug(categoria)
    url_artigo = f"{BLOG_BASE_URL}{slug}.html"
    meta_description = piece.corpo.get("meta_description", "")
    resumo = piece.corpo.get("resumo", "")

    html_artigo = renderizar_artigo_html(
        titulo=titulo,
        meta_description=meta_description,
        categoria=categoria,
        resumo=resumo,
        corpo_html=piece.corpo["html"],
        slug=slug,
        data_publicacao=hoje_brasilia(),
    )

    # Capa pronta (foto escolhida à mão, enviada para a pasta de mídia) tem
    # prioridade sobre a capa simples gerada.
    capa_pronta = piece.corpo.get("capa_arquivo")
    if capa_pronta and (MEDIA_DIR / capa_pronta).exists():
        capa_bytes = (MEDIA_DIR / capa_pronta).read_bytes()
    else:
        caminho_capa_local = MEDIA_DIR / f"{agendamento.id}-capa.png"
        await renderizar_capa_artigo(
            titulo=titulo,
            categoria=categoria,
            identidade_visual=identidade_visual,
            caminho_saida=str(caminho_capa_local),
        )
        capa_bytes = caminho_capa_local.read_bytes()

    index_atual = (await sftp.download(f"{settings.BLOG_SFTP_PATH}index.html")).decode("utf-8")
    sitemap_atual = (await sftp.download(f"{settings.BLOG_SFTP_PATH}../sitemap.xml")).decode("utf-8")

    # SEO (schema com autora/OAB, FAQ, breadcrumb e "Continue lendo") e capa leve em JPG.
    relacionados = escolher_relacionados(cards_do_indice(index_atual), slug=slug, categoria_slug=categoria_slug)
    html_artigo = aplicar_seo(html_artigo, slug=slug, relacionados=relacionados, data_iso=hoje_brasilia().isoformat())
    capa_bytes = capa_para_jpg(capa_bytes)

    index_novo = inserir_card(
        index_atual,
        url=f"{slug}.html",
        imagem=f"capas/{slug}.jpg",
        categoria=categoria,
        categoria_slug=categoria_slug,
        titulo=titulo,
        resumo=resumo,
        tempo_leitura=estimar_tempo_leitura(piece.corpo["html"]),
    )
    sitemap_novo = inserir_sitemap_entry(
        sitemap_atual, url=url_artigo, data_iso=hoje_brasilia().isoformat()
    )

    await sftp.upload(f"{settings.BLOG_SFTP_PATH}{slug}.html", html_artigo.encode("utf-8"))
    await sftp.garantir_diretorio(f"{settings.BLOG_SFTP_PATH}capas")
    await sftp.upload(f"{settings.BLOG_SFTP_PATH}capas/{slug}.jpg", capa_bytes)
    await sftp.upload(f"{settings.BLOG_SFTP_PATH}index.html", index_novo.encode("utf-8"))
    await sftp.upload(f"{settings.BLOG_SFTP_PATH}../sitemap.xml", sitemap_novo.encode("utf-8"))
    # Buscadores e IAs: llms.txt com o artigo novo e aviso ao Bing (IndexNow), de onde o ChatGPT busca.
    await sftp.upload(f"{settings.BLOG_SFTP_PATH}../llms.txt", gerar_llms_txt(index_novo).encode("utf-8"))
    await avisar_indexnow([url_artigo, BLOG_BASE_URL])
    return url_artigo


async def _publicar_jornal(
    *, sftp: SFTPClient, piece: ContentPiece, agendamento: ScheduledPost, identidade_visual: dict,
) -> str:
    """Publica a edição semanal na mesma URL fixa (sobrescreve, não cria slug novo)."""
    titulo = piece.corpo["titulo"]
    url_jornal = f"{BLOG_BASE_URL}jornal.html"
    meta_description = piece.corpo.get("meta_description", "")
    resumo = piece.corpo.get("resumo", "")

    html_jornal = renderizar_jornal_html(
        titulo=titulo,
        meta_description=meta_description,
        resumo=resumo,
        corpo_html=piece.corpo["html"],
        data_publicacao=hoje_brasilia(),
    )

    caminho_capa_local = MEDIA_DIR / f"{agendamento.id}-capa.png"
    await renderizar_capa_artigo(
        titulo=titulo,
        categoria="Jornal Jurídico",
        identidade_visual=identidade_visual,
        caminho_saida=str(caminho_capa_local),
    )
    capa_bytes = caminho_capa_local.read_bytes()

    index_atual = (await sftp.download(f"{settings.BLOG_SFTP_PATH}index.html")).decode("utf-8")
    sitemap_atual = (await sftp.download(f"{settings.BLOG_SFTP_PATH}../sitemap.xml")).decode("utf-8")

    index_novo = inserir_card(
        index_atual,
        url="jornal.html",
        imagem="capas/jornal.png",
        categoria="Jornal Jurídico",
        categoria_slug="jornal-juridico",
        titulo=titulo,
        resumo=resumo,
        tempo_leitura=estimar_tempo_leitura(piece.corpo["html"]),
    )
    sitemap_novo = inserir_sitemap_entry(
        sitemap_atual, url=url_jornal, data_iso=hoje_brasilia().isoformat()
    )

    await sftp.upload(f"{settings.BLOG_SFTP_PATH}jornal.html", html_jornal.encode("utf-8"))
    await sftp.garantir_diretorio(f"{settings.BLOG_SFTP_PATH}capas")
    await sftp.upload(f"{settings.BLOG_SFTP_PATH}capas/jornal.png", capa_bytes)
    await sftp.upload(f"{settings.BLOG_SFTP_PATH}index.html", index_novo.encode("utf-8"))
    await sftp.upload(f"{settings.BLOG_SFTP_PATH}../sitemap.xml", sitemap_novo.encode("utf-8"))
    return url_jornal
