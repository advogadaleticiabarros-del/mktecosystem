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
    rafa_t, rafa = await _cliente(db_session, "Rafaela Diniz", "rafaela-diniz", "estetica", "rafa@example.com")
    r = (await client.post("/producao/importar", headers=_h(rafa), json=[PUBLICADA, AGENDADA])).json()
    assert [x["acao"] for x in r] == ["criada", "criada"]

    sps = {sp.titulo: sp for sp in (await db_session.execute(select(ScheduledPost))).scalars().all()}
    assert sps["Pele bonita é pele respeitada"].status == "publicado"
    assert sps["Pele bonita é pele respeitada"].platform_post_id == "179"
    assert sps["Limpeza de pele"].status == "planejado" and sps["Limpeza de pele"].formato == "carrossel"
    assert all(sp.tenant_id == rafa_t.id for sp in sps.values())

    # de novo, com a agendada já publicada: atualiza, não duplica
    r2 = (await client.post("/producao/importar", headers=_h(rafa), json=[
        PUBLICADA, {**AGENDADA, "situacao": "publicado", "media_id": "180"}])).json()
    assert [x["acao"] for x in r2] == ["atualizada", "atualizada"]
    db_session.expire_all()
    pecas = (await db_session.execute(select(ContentPiece))).scalars().all()
    assert len(pecas) == 2 and {p.status for p in pecas} == {"publicado"}
    assert len((await db_session.execute(select(ScheduledPost))).scalars().all()) == 2


@pytest.mark.anyio
async def test_sem_data_fica_guardada_e_erro_nao_derruba_as_outras(client, db_session):
    _, rafa = await _cliente(db_session, "Rafaela Diniz", "rafaela-diniz", "estetica", "rafa@example.com")
    sem_data = {**AGENDADA, "origem_id": "reels-x", "tipo": "reels", "situacao": "sem_data", "data": None,
                "imagens": [], "video": "https://exemplo/v.mp4", "capa": "https://exemplo/c.jpg"}
    ruim = {**AGENDADA, "origem_id": "ruim", "data": None}
    r = (await client.post("/producao/importar", headers=_h(rafa), json=[sem_data, ruim])).json()
    assert r[0]["acao"] == "criada" and "precisa de data" in r[1]["erro"]
    peca = (await db_session.execute(select(ContentPiece))).scalar_one()
    assert peca.corpo["reserva"] and peca.corpo["video"].endswith("v.mp4") and peca.status == "aprovado"
    assert (await db_session.execute(select(ScheduledPost))).first() is None
