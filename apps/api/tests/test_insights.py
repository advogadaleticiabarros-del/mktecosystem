from unittest.mock import AsyncMock, patch

import pytest

from app.core.security import create_access_token, hash_password
from app.models.tenant import Tenant, TenantConfig
from app.models.user import User
from app.services.insights import _coletar_dados


async def _setup(db):
    tenant = Tenant(nome="Letícia", slug="leticia-barros", nicho="juridico")
    db.add(tenant)
    await db.flush()
    db.add(TenantConfig(tenant_id=tenant.id, voz={}))
    user = User(
        tenant_id=tenant.id,
        email="l@example.com",
        nome="L",
        hashed_password=hash_password("senha"),
        role="owner",
    )
    db.add(user)
    await db.commit()
    return tenant, user


@pytest.mark.anyio
async def test_coletar_dados_resume_o_banco(db_session):
    tenant, _ = await _setup(db_session)
    dados = await _coletar_dados(db_session, tenant.id)
    assert "Pautas pesquisadas: 0" in dados
    assert "Contatos ativos na lista da newsletter: 0" in dados


@pytest.mark.anyio
async def test_insights_endpoint_retorna_dicas(client, db_session):
    tenant, user = await _setup(db_session)
    token = create_access_token(user.id)

    mock_ai = AsyncMock()
    mock_ai.generate_json.return_value = {
        "dicas": [
            {
                "titulo": "Ative a captura de contatos",
                "diagnostico": "Nenhum contato ativo na base.",
                "acao": "Publique a landing page com o formulário.",
            },
            {"diagnostico": "sem título, deve ser filtrada", "acao": "x"},
        ]
    }
    with patch("app.routers.dashboard.get_ai_client", return_value=mock_ai):
        resp = await client.post(
            "/dashboard/insights", headers={"Authorization": f"Bearer {token}"}
        )
    assert resp.status_code == 200
    dicas = resp.json()["dicas"]
    assert len(dicas) == 1
    assert dicas[0]["titulo"] == "Ative a captura de contatos"


async def _peca(db, tenant, tipo="reels"):
    from app.models.content_piece import ContentPiece
    from app.models.pauta import Pauta

    pauta = Pauta(tenant_id=tenant.id, titulo="T", angulo="direitos", area="Trabalhista",
                  origem="buscada", fonte="x", relevante_para_conteudo=True, status="sugerida")
    db.add(pauta)
    await db.flush()
    piece = ContentPiece(tenant_id=tenant.id, pauta_id=pauta.id, tipo=tipo, corpo={}, status="aprovado")
    db.add(piece)
    await db.flush()
    return piece


@pytest.mark.anyio
async def test_fila_futura_nao_conta_como_atrasada(db_session):
    from datetime import date, timedelta

    from app.models.scheduled_post import ScheduledPost

    tenant, _ = await _setup(db_session)
    hoje = date.today()
    for i in range(1, 15):  # 14 dias de fila, 2 por dia
        for h in ("12:00", "19:00"):
            db_session.add(ScheduledPost(tenant_id=tenant.id, titulo="f", canal="instagram",
                                         formato="reels", data_agendada=hoje + timedelta(days=i),
                                         horario=h, status="pronto"))
    db_session.add(ScheduledPost(tenant_id=tenant.id, titulo="story velho", canal="instagram",
                                 formato="story", data_agendada=hoje - timedelta(days=40), status="pronto"))
    await db_session.commit()

    dados = await _coletar_dados(db_session, tenant.id)
    assert "Atrasadas (data passou e não saíram): 1" in dados
    assert "story: 1" in dados
    assert "Fila futura já agendada: 28" in dados
    assert "2.0 por dia" in dados


@pytest.mark.anyio
async def test_publicados_contam_pela_agenda_e_incluem_blog(db_session):
    from datetime import date, timedelta

    from app.models.scheduled_post import ScheduledPost

    tenant, _ = await _setup(db_session)
    hoje = date.today()
    for canal, formato, n in (("instagram", "reels", 3), ("instagram", "carrossel", 2), ("blog", "artigo", 4)):
        for i in range(n):
            db_session.add(ScheduledPost(tenant_id=tenant.id, titulo="p", canal=canal, formato=formato,
                                         data_agendada=hoje - timedelta(days=i + 1), status="publicado"))
    db_session.add(ScheduledPost(tenant_id=tenant.id, titulo="antigo", canal="blog", formato="artigo",
                                 data_agendada=hoje - timedelta(days=60), status="publicado"))
    await db_session.commit()

    dados = await _coletar_dados(db_session, tenant.id)
    assert "Publicadas de fato na janela: 9" in dados
    assert "blog/artigo: 4" in dados
    assert "instagram/reels: 3" in dados


@pytest.mark.anyio
async def test_correcoes_antigas_ficam_de_fora(db_session):
    from datetime import datetime, timedelta, timezone

    from app.models.marketing_memory import MarketingMemory

    tenant, _ = await _setup(db_session)
    piece = await _peca(db_session, tenant)
    recente = (datetime.now(timezone.utc) - timedelta(days=3)).isoformat()
    for texto, em in (("pedido recente de ajuste", recente), ("pontos dourados antigos", "2026-01-10T13:00:00Z")):
        db_session.add(MarketingMemory(tenant_id=tenant.id, content_piece_id=piece.id, tema="t",
                                       angulo="a", formato="reels", metricas={},
                                       aprendizado=f"campo 'pedido_alteracao': de null para {{\"texto\": \"{texto}\", \"em\": \"{em}\"}}"))
    await db_session.commit()

    dados = await _coletar_dados(db_session, tenant.id)
    assert "pedido recente de ajuste" in dados
    assert "pontos dourados antigos" not in dados


@pytest.mark.anyio
async def test_newsletter_enviada_sem_destinatario_aparece(db_session):
    from datetime import datetime, timezone

    from app.models.email_campaign import EmailCampaign

    tenant, _ = await _setup(db_session)
    db_session.add(EmailCampaign(tenant_id=tenant.id, tipo="newsletter", assunto="a", status="rascunho"))
    db_session.add(EmailCampaign(tenant_id=tenant.id, tipo="newsletter", assunto="b", status="enviado",
                                 enviado_em=datetime.now(timezone.utc)))
    await db_session.commit()

    dados = await _coletar_dados(db_session, tenant.id)
    assert "Newsletters na janela: 1 enviadas, 1 em rascunho esperando aprovação" in dados
