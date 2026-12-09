from datetime import date, timedelta
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest
from sqlalchemy import select

from app.models.content_piece import ContentPiece
from app.models.pauta import Pauta
from app.models.scheduled_post import ScheduledPost
from app.models.tenant import Tenant, TenantConfig
from app.services.blog_publisher import publicar_agendamentos_prontos

INDEX_FIXTURE = (
    '<div class="blog-grid" id="blogGridRecent"></div>'
    '<div class="blog-grid" id="blogGrid"></div>'
)
SITEMAP_FIXTURE = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"></urlset>\n'
)


async def _setup(db, status_piece="aprovado"):
    tenant = Tenant(nome="Letícia", slug="leticia-barros", nicho="juridico")
    db.add(tenant)
    await db.flush()
    db.add(TenantConfig(tenant_id=tenant.id, voz={}, identidade_visual={"cores": {}}, canais={"blog": True}))
    pauta = Pauta(
        tenant_id=tenant.id, titulo="Carga horária máxima CLT", angulo="direitos", area="Trabalhista",
        origem="manual", fonte="manual", relevante_para_conteudo=True,
    )
    db.add(pauta)
    await db.flush()
    piece = ContentPiece(
        tenant_id=tenant.id, pauta_id=pauta.id, tipo="artigo",
        corpo={
            "titulo": "Carga horária máxima CLT",
            "html": "<p>Conteúdo do artigo</p>",
            "meta_description": "Descrição SEO",
            "resumo": "Resumo curto",
        },
        status=status_piece,
    )
    db.add(piece)
    await db.flush()
    agendamento = ScheduledPost(
        tenant_id=tenant.id, content_piece_id=piece.id, titulo="Carga horária máxima CLT",
        canal="blog", formato="artigo",
        data_agendada=date.today() - timedelta(days=1), horario="11:00", status="pronto",
    )
    db.add(agendamento)
    await db.commit()
    return tenant, agendamento


async def _setup_jornal(db):
    tenant = Tenant(nome="Letícia", slug="leticia-barros", nicho="juridico")
    db.add(tenant)
    await db.flush()
    db.add(TenantConfig(tenant_id=tenant.id, voz={}, identidade_visual={"cores": {}}, canais={"blog": True}))
    pauta = Pauta(
        tenant_id=tenant.id, titulo="Radar Jurídico — NR-1", angulo="direitos", area="Trabalhista",
        origem="radar_juridico_manchete", fonte="chatgpt-radar", relevante_para_conteudo=True,
    )
    db.add(pauta)
    await db.flush()
    piece = ContentPiece(
        tenant_id=tenant.id, pauta_id=pauta.id, tipo="jornal",
        corpo={
            "titulo": "Radar Jurídico — NR-1",
            "html": "<p>Edição semanal</p>",
            "meta_description": "Resumo da semana",
            "resumo": "Resumo curto",
        },
        status="aprovado",
    )
    db.add(piece)
    await db.flush()
    agendamento = ScheduledPost(
        tenant_id=tenant.id, content_piece_id=piece.id, titulo="Radar Jurídico — NR-1",
        canal="blog", formato="newsletter",
        data_agendada=date.today() - timedelta(days=1), horario="11:00", status="pronto",
    )
    db.add(agendamento)
    await db.commit()
    return tenant, agendamento


async def _fake_renderizar_capa_artigo(*, titulo, categoria, identidade_visual, caminho_saida):
    # A implementação real (Playwright) grava o PNG em caminho_saida; o mock
    # precisa replicar isso, já que blog_publisher lê os bytes de volta do disco.
    Path(caminho_saida).write_bytes(b"fake-png-bytes")


@pytest.mark.anyio
async def test_publica_agendamento_pronto(db_session):
    tenant, agendamento = await _setup(db_session)

    with patch(
        "app.services.blog_publisher.renderizar_capa_artigo",
        new=AsyncMock(side_effect=_fake_renderizar_capa_artigo),
    ), patch(
        "app.services.blog_publisher.avisar_indexnow", new=AsyncMock(return_value=202)
    ) as indexnow, patch(
        "app.services.blog_publisher.SFTPClient"
    ) as MockSFTP:
        instancia = MockSFTP.return_value
        instancia.download = AsyncMock(side_effect=[INDEX_FIXTURE.encode(), SITEMAP_FIXTURE.encode()])
        instancia.upload = AsyncMock()
        instancia.garantir_diretorio = AsyncMock()
        instancia.close = AsyncMock()

        publicados = await publicar_agendamentos_prontos(db_session)

    url = "https://advogadaleticiabarros.com.br/blog/carga-horaria-maxima-clt.html"
    assert publicados == 1
    await db_session.refresh(agendamento)
    assert agendamento.status == "publicado"
    assert agendamento.platform_post_id == url
    piece = await db_session.get(ContentPiece, agendamento.content_piece_id)
    assert piece.status == "publicado"  # conta como postada no Editorial
    # 5 uploads: HTML do artigo, capa, index.html, sitemap.xml e llms.txt (com o artigo novo)
    assert instancia.upload.await_count == 5
    llms = {c.args[0]: c.args[1] for c in instancia.upload.await_args_list}["../llms.txt"].decode()
    assert f"[Carga horária máxima CLT]({url})" in llms
    indexnow.assert_awaited_once_with([url, "https://advogadaleticiabarros.com.br/blog/"])
    instancia.garantir_diretorio.assert_awaited_once_with("capas")
    instancia.close.assert_awaited_once()


@pytest.mark.anyio
async def test_publica_jornal_em_url_fixa(db_session):
    tenant, agendamento = await _setup_jornal(db_session)

    with patch(
        "app.services.blog_publisher.renderizar_capa_artigo",
        new=AsyncMock(side_effect=_fake_renderizar_capa_artigo),
    ), patch(
        "app.services.blog_publisher.SFTPClient"
    ) as MockSFTP:
        instancia = MockSFTP.return_value
        instancia.download = AsyncMock(side_effect=[INDEX_FIXTURE.encode(), SITEMAP_FIXTURE.encode()])
        instancia.upload = AsyncMock()
        instancia.garantir_diretorio = AsyncMock()
        instancia.close = AsyncMock()

        publicados = await publicar_agendamentos_prontos(db_session)

    assert publicados == 1
    await db_session.refresh(agendamento)
    assert agendamento.status == "publicado"
    assert agendamento.platform_post_id == "https://advogadaleticiabarros.com.br/blog/jornal.html"
    caminhos_upload = [chamada.args[0] for chamada in instancia.upload.await_args_list]
    assert "jornal.html" in caminhos_upload
    assert "capas/jornal.png" in caminhos_upload


@pytest.mark.anyio
async def test_content_piece_nao_aprovado_nao_publica(db_session):
    tenant, agendamento = await _setup(db_session, status_piece="rascunho")

    with patch("app.services.blog_publisher.renderizar_capa_artigo", new=AsyncMock()), patch(
        "app.services.blog_publisher.SFTPClient"
    ) as MockSFTP:
        publicados = await publicar_agendamentos_prontos(db_session)

    assert publicados == 0
    MockSFTP.assert_not_called()
    await db_session.refresh(agendamento)
    assert agendamento.status == "pronto"


@pytest.mark.anyio
async def test_falha_incrementa_tentativas_e_marca_erro_apos_3(db_session):
    tenant, agendamento = await _setup(db_session)
    agendamento.tentativas = 2
    await db_session.commit()

    with patch("app.services.blog_publisher.renderizar_capa_artigo", new=AsyncMock()), patch(
        "app.services.blog_publisher.SFTPClient"
    ) as MockSFTP:
        instancia = MockSFTP.return_value
        instancia.download = AsyncMock(side_effect=Exception("falha de conexão"))
        instancia.upload = AsyncMock()
        instancia.close = AsyncMock()

        publicados = await publicar_agendamentos_prontos(db_session)

    assert publicados == 0
    await db_session.refresh(agendamento)
    assert agendamento.status == "erro"
    assert agendamento.tentativas == 3


@pytest.mark.anyio
async def test_artigo_com_capa_pronta_e_slug_definido_usa_os_dois(db_session, tmp_path):
    tenant, agendamento = await _setup(db_session)
    piece = await db_session.get(ContentPiece, agendamento.content_piece_id)
    (tmp_path / "capa-pet.png").write_bytes(b"foto-de-verdade")
    piece.corpo = {**piece.corpo, "slug": "guarda-de-pet", "capa_arquivo": "capa-pet.png"}
    await db_session.commit()

    renderizar = AsyncMock()
    with patch("app.services.blog_publisher.renderizar_capa_artigo", new=renderizar), patch(
        "app.services.blog_publisher.MEDIA_DIR", tmp_path
    ), patch("app.services.blog_publisher.SFTPClient") as MockSFTP:
        instancia = MockSFTP.return_value
        instancia.download = AsyncMock(side_effect=[INDEX_FIXTURE.encode(), SITEMAP_FIXTURE.encode()])
        instancia.upload = AsyncMock()
        instancia.garantir_diretorio = AsyncMock()
        instancia.close = AsyncMock()
        assert await publicar_agendamentos_prontos(db_session) == 1

    renderizar.assert_not_awaited()
    enviados = {c.args[0]: c.args[1] for c in instancia.upload.await_args_list}
    assert enviados["capas/guarda-de-pet.jpg"] == b"foto-de-verdade"  # bytes inválidos seguem como vieram
    assert "guarda-de-pet.html" in enviados


async def _setup_wordpress(db, canais):
    tenant = Tenant(nome="ProSystem", slug="prosystem", nicho="software")
    db.add(tenant)
    await db.flush()
    db.add(TenantConfig(tenant_id=tenant.id, voz={}, identidade_visual={}, canais=canais))
    pauta = Pauta(tenant_id=tenant.id, titulo="Margem no varejo", angulo="gestão", area="gestao",
                  origem="manual", fonte="manual", relevante_para_conteudo=True)
    db.add(pauta)
    await db.flush()
    piece = ContentPiece(tenant_id=tenant.id, pauta_id=pauta.id, tipo="artigo", status="aprovado", corpo={
        "titulo": "Margem no varejo", "html": "<p>x</p>",
        "wordpress": {"slug": "margem-no-varejo", "capa_url": "https://orbit/media/capa.jpg"}})
    db.add(piece)
    await db.flush()
    agendamento = ScheduledPost(tenant_id=tenant.id, content_piece_id=piece.id, titulo="Margem no varejo",
                                canal="blog", formato="artigo", data_agendada=date.today() - timedelta(days=1),
                                horario="11:00", status="pronto")
    db.add(agendamento)
    await db.commit()
    return tenant, agendamento


@pytest.mark.anyio
async def test_cliente_sem_blog_configurado_nunca_usa_o_sftp_do_servidor(db_session):
    _, agendamento = await _setup_wordpress(db_session, canais={"blog": "https://prosystemnet.com/blog/"})

    with patch("app.services.blog_publisher.SFTPClient") as MockSFTP, patch(
        "app.services.blog_publisher.publicar_no_wordpress", new=AsyncMock()
    ) as wp:
        publicados = await publicar_agendamentos_prontos(db_session)

    assert publicados == 0
    MockSFTP.assert_not_called()
    wp.assert_not_awaited()
    await db_session.refresh(agendamento)
    assert agendamento.status == "pronto"


@pytest.mark.anyio
async def test_cliente_wordpress_publica_no_proprio_site_e_avisa_o_bing_dele(db_session):
    tenant, agendamento = await _setup_wordpress(
        db_session, canais={"blog_publicacao": {"tipo": "wordpress", "site": "https://prosystemnet.com"}})
    link = "https://prosystemnet.com/blog/margem-no-varejo/"
    chaves = {"wordpress": "orbit abcd efgh", "bing": "chave-bing"}

    async def _chave(db, tenant_id, provedor):
        assert tenant_id == tenant.id
        return chaves.get(provedor)

    with patch("app.services.blog_publisher.SFTPClient") as MockSFTP, patch(
        "app.services.blog_publisher.obter_chave", new=AsyncMock(side_effect=_chave)
    ), patch("app.services.blog_publisher.publicar_no_wordpress", new=AsyncMock(return_value=link)) as wp, patch(
        "app.services.blog_publisher.avisar_bing", new=AsyncMock()
    ) as bing:
        publicados = await publicar_agendamentos_prontos(db_session)

    assert publicados == 1
    MockSFTP.assert_not_called()
    wp.assert_awaited_once_with("https://prosystemnet.com", "orbit abcd efgh",
                                {"slug": "margem-no-varejo", "capa_url": "https://orbit/media/capa.jpg"})
    bing.assert_awaited_once_with("chave-bing", [link, "https://prosystemnet.com/blog/"], site="https://prosystemnet.com")
    await db_session.refresh(agendamento)
    assert (agendamento.status, agendamento.platform_post_id) == ("publicado", link)


@pytest.mark.anyio
async def test_wordpress_sem_senha_conta_tentativa(db_session):
    _, agendamento = await _setup_wordpress(
        db_session, canais={"blog_publicacao": {"tipo": "wordpress", "site": "https://prosystemnet.com"}})

    with patch("app.services.blog_publisher.obter_chave", new=AsyncMock(return_value=None)), patch(
        "app.services.blog_publisher.publicar_no_wordpress", new=AsyncMock()
    ) as wp:
        publicados = await publicar_agendamentos_prontos(db_session)

    assert publicados == 0
    wp.assert_not_awaited()
    await db_session.refresh(agendamento)
    assert (agendamento.status, agendamento.tentativas) == ("pronto", 1)
