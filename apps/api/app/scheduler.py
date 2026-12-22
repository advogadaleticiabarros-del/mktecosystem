"""Agendador in-process: boas-vindas/newsletter de hora em hora, rascunho às segundas.

Ativado só com ENABLE_SCHEDULER=true (produção). Em dev/testes fica desligado
para não disparar envios acidentais.
"""
import logging
from datetime import datetime, timezone

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy import select

from app.config import settings
from app.db import SessionLocal
from app.integrations.ai.fabrica import criar_ia
from app.integrations.ai.gemini import GeminiClient
from app.integrations.ai.groq_client import GroqClient
from app.integrations.email.resend_client import ResendClient
from app.integrations.search.busca_web import criar_busca_noticias
from app.models.content_piece import ContentPiece
from app.models.pauta import Pauta
from app.models.tenant import Tenant
from app.services.blog_publisher import publicar_agendamentos_prontos as publicar_blog_prontos
from app.services.email_campaigns import gerar_rascunho_newsletter
from app.services.email_sender import processar_boas_vindas, processar_fila_newsletter
from app.services.central_google import atualizar_todos as atualizar_paineis_google
from app.services.central_google import publicar_posts_prontos as publicar_posts_google
from app.services.google_business_metrics import coletar_metricas_google_business
from app.services.linkedin import publicar_prontos as publicar_linkedin_prontos
from app.services.tiktok import publicar_fila_tiktok
from app.services.licenca_satelis import sincronizar as sincronizar_licencas
from app.services.coleta_instagram import coletar_instagram
from app.services.instagram_metrics import coletar_metricas_diarias
from app.services.instagram_publisher import publicar_agendamentos_prontos
from app.services.chaves_api import obter_chave
from app.services.jornalista import apurar, criar_jornalista
from app.services.radar_referencias import LeitorInstagram, vigiar
from app.services.verificacao_atualidade import pautas_para_verificar, verificar_atualidade
from app.services.agendamento_horario import hoje_brasilia

logger = logging.getLogger(__name__)


def _resend() -> ResendClient:
    return ResendClient(api_key=settings.RESEND_API_KEY, sender=settings.EMAIL_FROM)


async def job_envios() -> None:
    async with SessionLocal() as db:
        resend = _resend()
        bv = await processar_boas_vindas(db, resend)
        nl = await processar_fila_newsletter(db, resend)
        ig = await publicar_agendamentos_prontos(db)
        blog = await publicar_blog_prontos(db)
        gpost = await publicar_posts_google(db)
        lin = await publicar_linkedin_prontos(db)
        if bv or nl or ig or blog or gpost or lin:
            logger.info(
                "Envios: %d boas-vindas, %d newsletter, %d Instagram, %d blog, %d Google, %d LinkedIn.",
                bv, nl, ig, blog, gpost, lin,
            )


async def job_tiktok() -> None:
    """Fila própria do TikTok, na grade de services/tiktok.py (envio de vídeo é lento: job à parte)."""
    async with SessionLocal() as db:
        enviados = await publicar_fila_tiktok(db)
        if enviados:
            logger.info("TikTok: %d Reels enviados.", enviados)


async def job_metricas_fontes_externas() -> None:
    async with SessionLocal() as db:
        ig = await coletar_metricas_diarias(db)
        await coletar_instagram(db)
        gmb = await coletar_metricas_google_business(db)
        paineis = await atualizar_paineis_google(db)
        if ig or gmb or paineis:
            logger.info(
                "Métricas coletadas: %d Instagram, %d Google Meu Negócio, %d painéis do Google.", ig, gmb, paineis
            )


async def job_rascunho_newsletter() -> None:
    async with SessionLocal() as db:
        ai = criar_ia() or GeminiClient(api_key=settings.GEMINI_API_KEY)
        tenants = (await db.execute(select(Tenant).where(Tenant.ativo))).scalars().all()
        for tenant in tenants:
            try:
                campanha = await gerar_rascunho_newsletter(db, tenant.id, ai)
                if campanha is not None:
                    logger.info("Rascunho de newsletter criado para %s.", tenant.slug)
            except Exception:
                logger.exception("Falha ao gerar newsletter para %s", tenant.slug)


async def job_verificacao_atualidade() -> None:
    """Reverifica pautas e peças que vão ao ar logo — pega mudanças de lei/decisão que aconteceram depois da
    aprovação (foi assim que a revisão da vida toda quase saiu errada, 2026-07-30).

    Desde 04/12/2026 só o que vai ao ar nos próximos dias e as pautas aprovadas, cada pauta no máximo 1 vez por
    semana (`pautas_para_verificar`): conferir tudo todo dia gastava ~1.000 buscas por dia. O alerta da pauta vale
    para as peças dela que ainda não saíram.
    """
    busca = criar_busca_noticias()  # Google Notícias, sem custo (04/12/2026)

    ai = GroqClient(api_key=settings.GROQ_API_KEY)
    total = 0
    async with SessionLocal() as db:
        agora = datetime.now(timezone.utc)
        for pauta in await pautas_para_verificar(db, hoje_brasilia(), agora):
            alerta, verificado_em = await verificar_atualidade(pauta.titulo, pauta.area, ai, busca)
            pauta.alerta_atualidade = alerta
            pauta.verificado_em = verificado_em
            pecas = (await db.execute(select(ContentPiece).where(
                ContentPiece.pauta_id == pauta.id, ContentPiece.status != "publicado"))).scalars().all()
            for piece in pecas:
                piece.alerta_atualidade = alerta
                piece.verificado_em = verificado_em
            if alerta:
                total += 1
        await db.commit()

    if total:
        logger.warning("Verificação de atualidade: %d pautas com alerta de desatualização.", total)


async def job_jornalista() -> None:
    """Ronda diária do Jornalista: apura notícias reais das áreas do escritório
    e deixa pautas prontas (com fontes e selo de verificação) às 07h40."""
    async with SessionLocal() as db:
        tenants = (await db.execute(select(Tenant).where(Tenant.ativo))).scalars().all()
        for tenant in tenants:
            jornalista = criar_jornalista(openai_key=await obter_chave(db, tenant.id, "openai"))
            if jornalista is None:
                logger.warning("Jornalista desligado: sem GEMINI_API_KEY.")
                return
            buscador, redator = jornalista
            try:
                pautas = await apurar(db, tenant.id, buscador, redator, hoje_brasilia())
                logger.info("Jornalista: %d pautas novas para %s.", len(pautas), tenant.slug)
            except Exception:
                logger.exception("Jornalista falhou para %s", tenant.slug)


async def job_referencias() -> None:
    """Radar de referências (07h10): posts que bombaram nos perfis escolhidos pela
    Letícia (`TenantConfig.canais["referencias_instagram"]`) viram pautas sugeridas."""
    from datetime import datetime, timezone

    from app.core.crypto import decrypt_token
    from app.integrations.social.instagram_api import InstagramAPI
    from app.models.social_connection import SocialConnection
    from app.models.tenant import TenantConfig

    async with SessionLocal() as db:
        for tenant in (await db.execute(select(Tenant).where(Tenant.ativo))).scalars().all():
            config = (await db.execute(select(TenantConfig).where(TenantConfig.tenant_id == tenant.id))).scalar_one_or_none()
            perfis = ((config.canais or {}).get("referencias_instagram") if config else None) or []
            conexao = (await db.execute(select(SocialConnection).where(
                SocialConnection.tenant_id == tenant.id, SocialConnection.plataforma == "instagram",
                SocialConnection.status == "ativo"))).scalars().first()
            if not perfis or conexao is None:
                continue
            leitor = LeitorInstagram(InstagramAPI(decrypt_token(conexao.access_token_encrypted)), conexao.ig_user_id)
            try:
                pautas = await vigiar(db, tenant.id, leitor, perfis, datetime.now(timezone.utc))
                logger.info("Radar de referências: %d pautas novas para %s.", len(pautas), tenant.slug)
            except Exception:
                logger.exception("Radar de referências falhou para %s", tenant.slug)


async def job_licencas() -> None:
    async with SessionLocal() as db:
        logger.info("Licença Satelis: %s", await sincronizar_licencas(db))


def criar_scheduler() -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler(timezone="UTC")
    # a cada 5 min: post agendado para 19:00 sai até 19:05
    scheduler.add_job(job_envios, CronTrigger(minute="*/5"))
    # Satelis Central: na subida e a cada 15 min
    scheduler.add_job(job_licencas, CronTrigger(minute="*/15"), next_run_time=datetime.now(timezone.utc), max_instances=1, coalesce=True)
    scheduler.add_job(job_tiktok, CronTrigger(minute="*/10"), max_instances=1, coalesce=True)
    # Segunda 11:00 UTC = 08:00 em Brasília
    scheduler.add_job(job_rascunho_newsletter, CronTrigger(day_of_week="mon", hour=11))
    scheduler.add_job(job_metricas_fontes_externas, CronTrigger(hour=6))
    scheduler.add_job(job_verificacao_atualidade, CronTrigger(hour=5))
    # Todo dia 10:40 UTC = 07:40 em Brasília: pautas prontas quando ela abre o Orbit às 8h
    scheduler.add_job(job_jornalista, CronTrigger(hour=10, minute=40))
    scheduler.add_job(job_referencias, CronTrigger(hour=10, minute=10))  # 07h10 em Brasília
    return scheduler
