"""Importação de peças feitas fora do Orbit: idempotente, nunca deixa peça pronta para o Orbit publicar."""
import pytest
from sqlalchemy import select

from app.models.content_piece import ContentPiece
from app.models.scheduled_post import ScheduledPost
from tests.test_clientes import _cliente, _h

PUBLICADA = {"origem_id": "2026-10-14-1000-003", "tipo": "frase", "titulo": "Pele bonita é pele respeitada",
             "situacao": "publicado", "data": "2026-10-14", "hora": "10:00", "legenda": "Legenda",
             "imagens": ["https://exemplo/01.jpg"], "link_publicado": "https://www.instagram.com/p/x/",
             "media_id": "179"}
AGENDADA = {"origem_id": "2026-12-10-1900-080", "tipo": "carrossel", "titulo": "Limpeza de pele",
            "situacao": "agendado", "data": "2026-12-10", "hora": "19:00",
            "imagens": ["https://exemplo/01.jpg", "https://exemplo/02.jpg"]}


@pytest.mark.anyio
async def test_importa_publicada_e_agendada_sem_entregar_ao_publicador(client, db_session):
    outro_t, outro = await _cliente(db_session, "Estúdio Exemplo", "estudio-exemplo", "estetica", "outro@example.com")
    r = (await client.post("/producao/importar", headers=_h(outro), json=[PUBLICADA, AGENDADA])).json()
    assert [x["acao"] for x in r] == ["criada", "criada"]

    sps = {sp.titulo: sp for sp in (await db_session.execute(select(ScheduledPost))).scalars().all()}
    assert sps["Pele bonita é pele respeitada"].status == "publicado"
    assert sps["Pele bonita é pele respeitada"].platform_post_id == "179"
    assert sps["Limpeza de pele"].status == "planejado" and sps["Limpeza de pele"].formato == "carrossel"
    assert all(sp.tenant_id == outro_t.id for sp in sps.values())

    # de novo, com a agendada já publicada: atualiza, não duplica
    r2 = (await client.post("/producao/importar", headers=_h(outro), json=[
        PUBLICADA, {**AGENDADA, "situacao": "publicado", "media_id": "180"}])).json()
    assert [x["acao"] for x in r2] == ["atualizada", "atualizada"]
    db_session.expire_all()
    pecas = (await db_session.execute(select(ContentPiece))).scalars().all()
    assert len(pecas) == 2 and {p.status for p in pecas} == {"publicado"}
    assert len((await db_session.execute(select(ScheduledPost))).scalars().all()) == 2


@pytest.mark.anyio
async def test_sem_data_fica_guardada_e_erro_nao_derruba_as_outras(client, db_session):
    _, outro = await _cliente(db_session, "Estúdio Exemplo", "estudio-exemplo", "estetica", "outro@example.com")
    sem_data = {**AGENDADA, "origem_id": "reels-x", "tipo": "reels", "situacao": "sem_data", "data": None,
                "imagens": [], "video": "https://exemplo/v.mp4", "capa": "https://exemplo/c.jpg"}
    ruim = {**AGENDADA, "origem_id": "ruim", "data": None}
    r = (await client.post("/producao/importar", headers=_h(outro), json=[sem_data, ruim])).json()
    assert r[0]["acao"] == "criada" and "precisa de data" in r[1]["erro"]
    peca = (await db_session.execute(select(ContentPiece))).scalar_one()
    assert peca.corpo["reserva"] and peca.corpo["video"].endswith("v.mp4") and peca.status == "aprovado"
    assert (await db_session.execute(select(ScheduledPost))).first() is None


# --- Publicação pelo Orbit (03/12/2026: "vamos ligar tudo dela no Orbit") -----------------------------------------
from datetime import date, timedelta
from unittest.mock import AsyncMock, patch

from app.core.crypto import encrypt_token
from app.models.social_connection import SocialConnection
from app.models.tenant import TenantConfig
from app.services.instagram_publisher import publicar_agendamentos_prontos


async def _orbit_publica(db, tenant, **canais):
    cfg = (await db.execute(select(TenantConfig).where(TenantConfig.tenant_id == tenant.id))).scalar_one()
    cfg.canais = {"publicacao_pelo_orbit": True, **canais}
    db.add(SocialConnection(tenant_id=tenant.id, plataforma="instagram", page_id="1", ig_user_id="ig-outro",
                            nome_conta="outro", access_token_encrypted=encrypt_token("t"), status="ativo"))
    await db.commit()


@pytest.mark.anyio
async def test_com_publicacao_pelo_orbit_so_o_futuro_automatico_fica_pronto(client, db_session):
    outro_t, outro = await _cliente(db_session, "Estúdio Exemplo", "estudio-exemplo", "estetica", "outro@example.com")
    await _orbit_publica(db_session, outro_t)
    amanha = (date.today() + timedelta(days=2)).isoformat()
    ontem = (date.today() - timedelta(days=2)).isoformat()
    pecas = [{**AGENDADA, "origem_id": "futura", "data": amanha},
             {**AGENDADA, "origem_id": "manual", "data": amanha, "publicacao_manual": True},
             {**AGENDADA, "origem_id": "passada", "data": ontem}]
    await client.post("/producao/importar", headers=_h(outro), json=pecas)
    status = [sp.status for sp in (await db_session.execute(select(ScheduledPost))).scalars().all()]
    assert sorted(status) == ["planejado", "planejado", "pronto"]

    # o Orbit publicou a futura; importar de novo (o projeto de origem não sabe) não põe na fila outra vez
    sp = (await db_session.execute(select(ScheduledPost).where(ScheduledPost.status == "pronto"))).scalar_one()
    sp.status = "publicado"
    await db_session.commit()
    await client.post("/producao/importar", headers=_h(outro), json=pecas)
    db_session.expire_all()
    assert (await db_session.execute(select(ScheduledPost).where(ScheduledPost.status == "pronto"))).first() is None


@pytest.mark.anyio
async def test_publicador_posta_arte_importada_e_stories_so_de_quem_pediu(client, db_session, tmp_path):
    outro_t, outro = await _cliente(db_session, "Estúdio Exemplo", "estudio-exemplo", "estetica", "outro@example.com")
    leticia_t, leticia = await _cliente(db_session, "Letícia", "leticia-barros", "juridico", "l@example.com")
    await _orbit_publica(db_session, outro_t, stories_automaticos=True)
    await _orbit_publica(db_session, leticia_t)
    hoje = date.today().isoformat()
    frase = {**PUBLICADA, "origem_id": "frase", "situacao": "agendado", "data": hoje, "hora": "00:00",
             "imagens": ["https://x/frase.jpg"], "primeiro_comentario": "📚 Fonte"}
    story = {**PUBLICADA, "origem_id": "story", "tipo": "stories", "situacao": "agendado", "data": hoje,
             "hora": "00:00", "imagens": ["https://x/s1.jpg", "https://x/s2.jpg"]}
    for h in (_h(outro), _h(leticia)):
        await client.post("/producao/importar", headers=h, json=[frase, story])
    # importadas com hora já passada ficam planejadas; o publicador só pega "pronto": simula que entraram a tempo
    for sp in (await db_session.execute(select(ScheduledPost))).scalars().all():
        sp.status = "pronto"
    await db_session.commit()

    with patch("app.services.instagram_publisher.InstagramAPI") as MockAPI, \
            patch("app.services.instagram_publisher.MEDIA_DIR", tmp_path), \
            patch("app.services.instagram_publisher.settings.INSTAGRAM_LOCATION_ID", "local-do-escritorio"):
        api = MockAPI.return_value
        api.publicar_imagem_unica = AsyncMock(return_value="p1")
        api.publicar_story = AsyncMock(side_effect=["s1", "s2"])
        api.comentar = AsyncMock()
        assert await publicar_agendamentos_prontos(db_session) == 3  # 2 frases + 1 sequência de stories (só do outro cliente)

    locais = sorted(str(c.kwargs["location_id"]) for c in api.publicar_imagem_unica.await_args_list)
    assert locais == ["None", "local-do-escritorio"]  # o outro cliente não sai com o endereço da Letícia
    assert [c.args[1] for c in api.publicar_story.await_args_list] == ["https://x/s1.jpg", "https://x/s2.jpg"]
    assert api.publicar_imagem_unica.await_args_list[0].args[1] == "https://x/frase.jpg"
    story_leticia = (await db_session.execute(select(ScheduledPost).where(
        ScheduledPost.tenant_id == leticia_t.id, ScheduledPost.formato == "story"))).scalar_one()
    assert story_leticia.status == "pronto"  # o da Letícia continua para ela postar à mão


# --- Criação feita fora do Orbit vai para "Para aprovar" (03/12/2026: "toda a criação vá para lá") ---------------

def _para_aprovar(**extra):
    quarta = date.today() + timedelta(days=(2 - date.today().weekday()) % 7 + 7)  # uma quarta-feira futura
    return {**AGENDADA, "origem_id": "criacao-1", "tipo": "reels", "situacao": "para_aprovar",
            "data": quarta.isoformat(), "hora": "20:30", "imagens": [], "video": "https://exemplo/v1.mp4",
            "capa": "https://exemplo/c1.jpg", **extra}


async def _peca_unica(db):
    db.expire_all()
    return (await db.execute(select(ContentPiece))).scalar_one()


@pytest.mark.anyio
async def test_para_aprovar_entra_na_fila_sem_agendamento(client, db_session):
    _, outro = await _cliente(db_session, "Estúdio Exemplo", "estudio-exemplo", "estetica", "outro@example.com")
    h = _h(outro)
    r = (await client.post("/producao/importar", headers=h, json=[_para_aprovar()])).json()
    assert r[0]["acao"] == "criada"
    peca = await _peca_unica(db_session)
    assert peca.status == "rascunho" and peca.corpo["programacao"]["hora"] == "20:30"
    assert (await db_session.execute(select(ScheduledPost))).first() is None

    # refeita no projeto antes de alguém aprovar: atualiza a mesma peça
    await client.post("/producao/importar", headers=h, json=[_para_aprovar(legenda="Nova")])
    peca = await _peca_unica(db_session)
    assert peca.status == "rascunho" and peca.corpo["legenda"] == "Nova"


@pytest.mark.anyio
async def test_aprovar_no_orbit_agenda_na_data_do_projeto_e_importar_de_novo_nao_desfaz(client, db_session):
    outro_t, outro = await _cliente(db_session, "Estúdio Exemplo", "estudio-exemplo", "estetica", "outro@example.com")
    h = _h(outro)
    await _orbit_publica(db_session, outro_t)
    item = _para_aprovar()
    await client.post("/producao/importar", headers=h, json=[item])
    peca = await _peca_unica(db_session)
    r = await client.patch(f"/content/{peca.id}", headers=h, json={"status": "aprovado"})
    assert r.status_code == 200, r.text

    sp = (await db_session.execute(select(ScheduledPost))).scalar_one()
    # a data e a hora combinadas no projeto do cliente valem (a grade de Reels da advocacia não se aplica)
    assert sp.data_agendada.isoformat() == item["data"] and sp.horario == "20:30" and sp.status == "pronto"

    # o envio periódico manda a peça de novo como "para aprovar": a decisão do Orbit fica
    r2 = (await client.post("/producao/importar", headers=h, json=[_para_aprovar(legenda="Outra")])).json()
    assert r2[0]["acao"] == "mantida"
    peca = await _peca_unica(db_session)
    assert peca.status == "aprovado" and peca.corpo.get("legenda", "") != "Outra"
    assert len((await db_session.execute(select(ScheduledPost))).scalars().all()) == 1


@pytest.mark.anyio
async def test_alteracao_pedida_volta_para_aprovar_quando_o_projeto_refaz(client, db_session):
    _, outro = await _cliente(db_session, "Estúdio Exemplo", "estudio-exemplo", "estetica", "outro@example.com")
    h = _h(outro)
    await client.post("/producao/importar", headers=h, json=[_para_aprovar()])
    peca = await _peca_unica(db_session)
    await client.patch(f"/content/{peca.id}", headers=h, json={"status": "ajuste"})

    # mesma peça, sem mudança: continua esperando o ajuste
    await client.post("/producao/importar", headers=h, json=[_para_aprovar()])
    assert (await _peca_unica(db_session)).status == "ajuste"

    # refeita: volta para "Para aprovar", com a arte nova
    await client.post("/producao/importar", headers=h, json=[_para_aprovar(video="https://exemplo/v2.mp4")])
    peca = await _peca_unica(db_session)
    assert peca.status == "rascunho" and peca.corpo["video"].endswith("v2.mp4")


@pytest.mark.anyio
async def test_reprovada_no_orbit_nao_volta(client, db_session):
    _, outro = await _cliente(db_session, "Estúdio Exemplo", "estudio-exemplo", "estetica", "outro@example.com")
    h = _h(outro)
    await client.post("/producao/importar", headers=h, json=[_para_aprovar()])
    peca = await _peca_unica(db_session)
    await client.patch(f"/content/{peca.id}", headers=h, json={"status": "rejeitado"})
    r = (await client.post("/producao/importar", headers=h, json=[_para_aprovar()])).json()
    assert r[0]["acao"] == "mantida" and (await _peca_unica(db_session)).status == "rejeitado"


@pytest.mark.anyio
async def test_agendada_que_volta_para_aprovar_sai_da_agenda_e_aprovada_volta(client, db_session):
    outro_t, outro = await _cliente(db_session, "Estúdio Exemplo", "estudio-exemplo", "estetica", "outro@example.com")
    h = _h(outro)
    await _orbit_publica(db_session, outro_t)
    item = _para_aprovar(situacao="agendado")
    await client.post("/producao/importar", headers=h, json=[item])
    assert (await db_session.execute(select(ScheduledPost))).scalar_one().status == "pronto"
    # o remendo antigo do projeto do cliente devolvia a peça para a fila pela API, sem tirar da agenda
    peca = await _peca_unica(db_session)
    await client.patch(f"/content/{peca.id}", headers=h, json={"status": "rascunho"})

    # o projeto manda a mesma peça como "para aprovar": continua na fila e sai da agenda
    await client.post("/producao/importar", headers=h, json=[_para_aprovar()])
    peca = await _peca_unica(db_session)
    assert peca.status == "rascunho" and (await db_session.execute(select(ScheduledPost))).first() is None

    await client.patch(f"/content/{peca.id}", headers=h, json={"status": "aprovado"})
    sp = (await db_session.execute(select(ScheduledPost))).scalar_one()
    assert sp.status == "pronto" and sp.horario == "20:30"
