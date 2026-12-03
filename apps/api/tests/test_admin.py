"""Painel da administradora: clientes, usuários, horas e volume do mês."""
from datetime import date, datetime, timezone

import pytest
from sqlalchemy import select

from app.core.security import verify_password
from app.models.content_piece import ContentPiece
from app.models.pauta import Pauta
from app.models.scheduled_post import ScheduledPost
from app.models.user import User
from app.models.uso import Atividade
from app.services import uso
from app.services.painel_admin import resumo_do_mes
from tests.test_clientes import _cliente, _h


@pytest.fixture(autouse=True)
def _limpa_memoria_de_uso():
    uso._ja_gravadas.clear()


@pytest.mark.anyio
async def test_so_a_administradora_entra(client, db_session):
    _, outro = await _cliente(db_session, "Estúdio Exemplo", "estudio-exemplo", "estetica", "outro@example.com")
    assert (await client.get("/admin/resumo", headers=_h(outro))).status_code == 403
    assert (await client.post("/admin/clientes", headers=_h(outro), json={"nome": "X", "nicho": "software"})
            ).status_code == 403


@pytest.mark.anyio
async def test_cliente_e_usuario_novos_com_senha_gerada(client, db_session):
    _, admin = await _cliente(db_session, "Letícia", "leticia-barros", "juridico", "admin@example.com", role="admin")
    h = _h(admin)
    novo = (await client.post("/admin/clientes", headers=h, json={"nome": "Padaria Pão Bom", "nicho": "software"})
            ).json()
    assert novo["slug"] == "padaria-pao-bom" and novo["ativo"] is False
    assert (await client.post("/admin/clientes", headers=h, json={"nome": "X", "nicho": "pizzaria"})).status_code == 422

    r = (await client.post("/admin/usuarios", headers=h, json={
        "cliente_id": novo["id"], "nome": "Dona", "email": "Dona@Example.com"})).json()
    assert r["usuario"]["email"] == "dona@example.com" and len(r["senha"]) >= 12
    login = await client.post("/auth/login", json={"email": "dona@example.com", "password": r["senha"]})
    assert login.status_code == 200
    assert (await client.post("/admin/usuarios", headers=h, json={
        "cliente_id": novo["id"], "nome": "Outra", "email": "dona@example.com"})).status_code == 409

    s = (await client.post(f"/admin/usuarios/{r['usuario']['id']}/nova-senha", headers=h)).json()["senha"]
    salvo = (await db_session.execute(select(User).where(User.email == "dona@example.com"))).scalar_one()
    await db_session.refresh(salvo)
    assert verify_password(s, salvo.hashed_password)

    ligado = (await client.patch(f"/admin/clientes/{novo['id']}", headers=h, json={"ativo": True})).json()
    assert ligado["ativo"] is True
    assert (await client.delete(f"/admin/usuarios/{admin.id}", headers=h)).status_code == 422
    assert (await client.patch(f"/admin/usuarios/{admin.id}", headers=h, json={"role": "owner"})).status_code == 422
    assert (await client.delete(f"/admin/usuarios/{r['usuario']['id']}", headers=h)).status_code == 204


@pytest.mark.anyio
async def test_uso_conta_janelas_de_5_minutos_por_cliente_e_canal(client, db_session):
    leticia, admin = await _cliente(db_session, "Letícia", "leticia-barros", "juridico", "admin@example.com",
                                    role="admin")
    outro_t, outro = await _cliente(db_session, "Estúdio Exemplo", "estudio-exemplo", "estetica", "outro@example.com")

    navegador = {**_h(outro), "User-Agent": "Mozilla/5.0"}
    await client.get("/auth/eu", headers=navegador)
    await client.get("/auth/eu", headers=navegador)  # mesma janela: não conta de novo
    await client.get("/auth/eu", headers={**_h(admin, outro_t), "User-Agent": "orbit-mcp/1.0"})
    await client.get("/admin/resumo", headers=_h(admin))  # painel da administradora não conta

    linhas = (await db_session.execute(select(Atividade))).scalars().all()
    assert len(linhas) == 2 and {a.tenant_id for a in linhas} == {outro_t.id}
    assert {a.canal for a in linhas} == {"painel", "claude"}

    t0 = datetime(2026, 11, 10, 13, 0, tzinfo=timezone.utc)
    for minuto in (0, 3, 7, 12):  # 3 janelas: 13:00, 13:05, 13:10
        await uso.registrar_uso(db_session, outro.id, outro_t.id, "Mozilla", t0.replace(minute=minuto))
    r = (await client.get("/admin/resumo?mes=2026-11", headers=_h(admin))).json()
    c = {x["slug"]: x for x in r["clientes"]}
    assert c["estudio-exemplo"]["horas"]["painel"] == 0.2  # 15 min
    assert c["leticia-barros"]["horas"]["total"] == 0


@pytest.mark.anyio
async def test_volume_e_horas_lancadas_do_mes(client, db_session):
    leticia, admin = await _cliente(db_session, "Letícia", "leticia-barros", "juridico", "admin@example.com",
                                    role="admin")
    outro_t, _ = await _cliente(db_session, "Estúdio Exemplo", "estudio-exemplo", "estetica", "outro@example.com")
    nov = datetime(2026, 11, 20, 15, tzinfo=timezone.utc)
    pauta = Pauta(tenant_id=outro_t.id, titulo="Limpeza de pele", angulo="x", area="Pele", origem="manual",
                  fonte="x", criado_em=nov)
    db_session.add(pauta)
    await db_session.flush()
    for tipo in ("carrossel", "carrossel", "estatico"):
        db_session.add(ContentPiece(tenant_id=outro_t.id, pauta_id=pauta.id, tipo=tipo, criado_em=nov))
    db_session.add(ScheduledPost(tenant_id=outro_t.id, titulo="a", canal="instagram", formato="carrossel",
                                 data_agendada=date(2026, 11, 21), status="publicado"))
    db_session.add(ScheduledPost(tenant_id=outro_t.id, titulo="b", canal="instagram", formato="carrossel",
                                 data_agendada=date(2026, 11, 22), status="planejado"))
    await db_session.commit()

    h = _h(admin)
    lanc = (await client.post("/admin/horas", headers=h, json={
        "cliente_id": str(outro_t.id), "data": "2026-11-05", "minutos": 90, "descricao": "Reunião de pauta"})).json()

    r = await resumo_do_mes(db_session, date(2026, 11, 1))
    outro = next(c for c in r["clientes"] if c["slug"] == "estudio-exemplo")
    assert outro["volume"]["pecas"] == 3 and outro["volume"]["pecas_por_tipo"] == {"carrossel": 2, "estatico": 1}
    assert outro["volume"]["publicacoes"] == 1 and outro["volume"]["pautas"] == 1
    assert outro["horas"]["lancadas"] == 1.5 and outro["lancamentos"][0]["quem"] == "Letícia"
    assert (await resumo_do_mes(db_session, date(2026, 12, 1)))["totais"]["pecas"] == 0

    assert (await client.delete(f"/admin/horas/{lanc['id']}", headers=h)).status_code == 204
    hist = (await client.get("/admin/historico?meses=3", headers=h)).json()
    assert len(hist) == 3 and "estudio-exemplo" in hist[-1]["clientes"]
