"""Produção (pedido de 01/12/2026): ver o editorial antes de programar, escolher a data e baixar o que foi produzido.

Dia ocupado: a Jessica decide na hora entre colocar no lugar (a peça que estava lá fica guardada sem data, nada é
apagado) ou publicar no mesmo dia em outro horário.
"""
import io
import uuid
import zipfile
from datetime import date, datetime, timedelta, timezone

import pytest
from sqlalchemy import select

from app.core.security import create_access_token, hash_password
from app.models.content_piece import ContentPiece
from app.models.pauta import Pauta
from app.models.scheduled_post import ScheduledPost
from app.models.tenant import Tenant, TenantConfig
from app.models.user import User
from app.services import editorial as ed

AGORA = datetime(2026, 12, 1, 15, 0, tzinfo=timezone.utc)  # 12h em Brasília
AMANHA = date(2026, 12, 2)  # quarta
GRADE = {"qua": {"12:00": "Carrossel", "19:00": "Reels Mito ou Lei"}}


async def _cliente(db):
    tenant = Tenant(nome="Advogada Letícia Barros", slug="leticia-barros", nicho="juridico")
    db.add(tenant)
    await db.flush()
    db.add(TenantConfig(tenant_id=tenant.id, voz={}, identidade_visual={}, ctas={}, regras_compliance={},
                        canais={"grade_semanal": GRADE}))
    user = User(tenant_id=tenant.id, email="l@example.com", nome="L", hashed_password=hash_password("s"), role="owner")
    db.add(user)
    pauta = Pauta(tenant_id=tenant.id, titulo="Férias", angulo="direitos", area="Trabalhista", origem="criacao",
                  fonte="x", relevante_para_conteudo=True, status="em_producao")
    db.add(pauta)
    await db.flush()
    return tenant, user, pauta


async def _peca(db, tenant, pauta, status="rascunho", tipo="carrossel", corpo=None):
    p = ContentPiece(tenant_id=tenant.id, pauta_id=pauta.id, tipo=tipo, status=status, versao=1,
                     corpo=corpo or {"imagem": "https://api/media/x-01.jpg"})
    db.add(p)
    await db.flush()
    return p


async def _agendado(db, tenant, piece, dia=AMANHA, hora="12:00", formato="carrossel", status="pronto"):
    sp = ScheduledPost(tenant_id=tenant.id, content_piece_id=piece.id if piece else None, titulo="Já estava",
                       canal="instagram", formato=formato, data_agendada=dia, horario=hora, status=status)
    db.add(sp)
    await db.flush()
    return sp


@pytest.mark.anyio
async def test_editorial_mostra_o_previsto_e_o_que_ja_esta_em_cada_dia(db_session):
    tenant, _, pauta = await _cliente(db_session)
    antiga = await _peca(db_session, tenant, pauta, status="aprovado", corpo={"imagens": ["https://a/1.jpg"]})
    await _agendado(db_session, tenant, antiga)
    reels = await _peca(db_session, tenant, pauta, status="aprovado", tipo="reels", corpo={"capa": "https://a/c.jpg"})
    await _agendado(db_session, tenant, reels, hora="19:00", formato="reels")

    dias = await ed.editorial(db_session, tenant.id, AMANHA, 2, GRADE)
    assert [d["data"] for d in dias] == ["2026-12-02", "2026-12-03"]
    quarta, quinta = dias
    assert quarta["semana"] == "qua" and quarta["previsto"]["12:00"] == "Carrossel"
    assert [(p["hora"], p["formato"], p["imagem"]) for p in quarta["posts"]] == [
        ("12:00", "carrossel", "https://a/1.jpg"), ("19:00", "reels", "https://a/c.jpg")]
    assert not quarta["feed_livre"] and quinta["feed_livre"] and quinta["previsto"] == {}


@pytest.mark.anyio
async def test_dia_ocupado_pergunta_antes_de_mexer(db_session):
    tenant, _, pauta = await _cliente(db_session)
    antiga = await _peca(db_session, tenant, pauta, status="aprovado")
    await _agendado(db_session, tenant, antiga)
    nova = await _peca(db_session, tenant, pauta)

    with pytest.raises(ed.DataOcupada) as erro:
        await ed.programar(db_session, nova, AMANHA, "12:00", agora=AGORA)
    assert erro.value.ocupante["titulo"] == "Já estava"
    assert "programacao" not in nova.corpo  # nada mudou


@pytest.mark.anyio
async def test_substituir_guarda_a_peca_antiga_sem_data(db_session):
    tenant, _, pauta = await _cliente(db_session)
    antiga = await _peca(db_session, tenant, pauta, status="aprovado", corpo={"imagem": "a", "programacao": {"data": "2026-12-02"}})
    await _agendado(db_session, tenant, antiga)
    nova = await _peca(db_session, tenant, pauta)

    r = await ed.programar(db_session, nova, AMANHA, "12:00", "substituir", agora=AGORA)
    assert nova.corpo["programacao"] == {"data": "2026-12-02", "hora": "12:00"} and r["guardadas"] == ["Já estava"]
    assert antiga.status == "aprovado" and antiga.corpo["sem_data"]["era"] == "2026-12-02"
    assert "programacao" not in antiga.corpo  # se for aprovada de novo, não volta sozinha para o mesmo dia
    assert (await db_session.execute(select(ScheduledPost))).scalars().all() == []
    assert [p["id"] for p in await ed.sem_data(db_session, tenant.id)] == [str(antiga.id)]

    # reposicionar a guardada: ela já está aprovada, então entra direto na agenda
    await ed.programar(db_session, antiga, date(2026, 12, 3), "12:00", agora=AGORA)
    sp = (await db_session.execute(select(ScheduledPost))).scalar_one()
    assert sp.content_piece_id == antiga.id and sp.data_agendada == date(2026, 12, 3)
    assert "sem_data" not in antiga.corpo and await ed.sem_data(db_session, tenant.id) == []


@pytest.mark.anyio
async def test_junto_no_mesmo_dia_so_em_outro_horario(db_session):
    tenant, _, pauta = await _cliente(db_session)
    antiga = await _peca(db_session, tenant, pauta, status="aprovado")
    await _agendado(db_session, tenant, antiga)
    nova = await _peca(db_session, tenant, pauta)

    with pytest.raises(ed.DataInvalida, match="horário"):
        await ed.programar(db_session, nova, AMANHA, "12:00", "junto", agora=AGORA)
    await ed.programar(db_session, nova, AMANHA, "09:00", "junto", agora=AGORA)
    assert nova.corpo["programacao"] == {"data": "2026-12-02", "hora": "09:00"}
    assert len((await db_session.execute(select(ScheduledPost))).scalars().all()) == 1  # a antiga continua


@pytest.mark.anyio
async def test_peca_aprovada_muda_de_data_e_reels_nao_ocupa_o_post(db_session):
    tenant, _, pauta = await _cliente(db_session)
    peca = await _peca(db_session, tenant, pauta, status="aprovado")
    sp = await _agendado(db_session, tenant, peca, dia=date(2026, 12, 10))
    reels = await _peca(db_session, tenant, pauta, status="aprovado", tipo="reels")
    await _agendado(db_session, tenant, reels, hora="19:00", formato="reels")

    await ed.programar(db_session, peca, AMANHA, "12:00", agora=AGORA)  # o Reels das 19h não conta como ocupado
    assert (sp.data_agendada, sp.horario) == (AMANHA, "12:00")


@pytest.mark.anyio
async def test_nao_programa_no_passado_nem_peca_publicada(db_session):
    tenant, _, pauta = await _cliente(db_session)
    nova = await _peca(db_session, tenant, pauta)
    with pytest.raises(ed.DataInvalida, match="passaram"):
        await ed.programar(db_session, nova, date(2026, 12, 1), "11:00", agora=AGORA)
    with pytest.raises(ed.DataInvalida):
        await ed.programar(db_session, nova, AMANHA, "25:00", agora=AGORA)
    publicada = await _peca(db_session, tenant, pauta, status="publicado")
    await _agendado(db_session, tenant, publicada, dia=date(2026, 11, 30), status="publicado")
    with pytest.raises(ed.DataInvalida, match="publicada"):
        await ed.programar(db_session, publicada, AMANHA, "12:00", agora=AGORA)


@pytest.mark.anyio
async def test_rotas_editorial_programar_e_baixar(client, db_session, tmp_path, monkeypatch):
    from app.routers import producao

    tenant, user, pauta = await _cliente(db_session)
    antiga = await _peca(db_session, tenant, pauta, status="aprovado")
    amanha = date.today() + timedelta(days=2)
    await _agendado(db_session, tenant, antiga, dia=amanha)
    (tmp_path / "c-01.jpg").write_bytes(b"p1")
    (tmp_path / "c-02.jpg").write_bytes(b"p2")
    nova = await _peca(db_session, tenant, pauta, corpo={
        "imagem": "https://api/media/c-01.jpg", "imagens": ["https://api/media/c-01.jpg", "https://api/media/c-02.jpg"],
        "legenda": "Legenda da peça", "primeiro_comentario": "📚 Base legal: CLT", "textos": {"alt": "Texto alternativo"}})
    await db_session.commit()
    monkeypatch.setattr(producao, "MEDIA_DIR", tmp_path)
    h = {"Authorization": f"Bearer {create_access_token(user.id)}"}

    r = await client.get(f"/producao/editorial?inicio={amanha.isoformat()}&dias=7", headers=h)
    assert r.status_code == 200, r.text
    assert r.json()["dias"][0]["posts"][0]["titulo"] == "Já estava" and len(r.json()["dias"]) == 7

    r = await client.post(f"/producao/{nova.id}/programar", headers=h, json={"data": amanha.isoformat(), "hora": "12:00"})
    assert r.status_code == 409 and r.json()["detail"]["ocupante"]["titulo"] == "Já estava"
    r = await client.post(f"/producao/{nova.id}/programar", headers=h,
                          json={"data": amanha.isoformat(), "hora": "12:00", "se_ocupado": "substituir"})
    assert r.status_code == 200, r.text
    assert len((await client.get("/producao/sem-data", headers=h)).json()) == 1

    r = await client.get(f"/producao/{nova.id}/baixar", headers=h)
    assert r.status_code == 200 and "attachment" in r.headers["content-disposition"]
    z = zipfile.ZipFile(io.BytesIO(r.content))
    assert sorted(z.namelist()) == ["pagina-01.jpg", "pagina-02.jpg", "textos.txt"]
    txt = z.read("textos.txt").decode("utf-8")
    assert "Legenda da peça" in txt and "Base legal" in txt and "Texto alternativo" in txt and amanha.strftime("%d/%m/%Y") in txt

    outro = uuid.uuid4()
    assert (await client.get(f"/producao/{outro}/baixar", headers=h)).status_code == 404
