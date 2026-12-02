"""Administradora troca de cliente pelo cabeçalho X-Cliente; cliente comum só vê a própria conta."""
import pytest
from sqlalchemy import select

from app.core.security import create_access_token, hash_password, verify_password
from app.models.tenant import Tenant, TenantConfig
from app.models.user import User


async def _cliente(db, nome, slug, nicho, email, role="owner", ativo=True):
    tenant = Tenant(nome=nome, slug=slug, nicho=nicho, ativo=ativo)
    db.add(tenant)
    await db.flush()
    db.add(TenantConfig(tenant_id=tenant.id, voz={}, identidade_visual={}, ctas={}, regras_compliance={}, canais={}))
    user = User(tenant_id=tenant.id, email=email, nome=nome, hashed_password=hash_password("senha-123"), role=role)
    db.add(user)
    await db.commit()
    return tenant, user


def _h(user, cliente=None):
    h = {"Authorization": f"Bearer {create_access_token(user.id)}"}
    if cliente:
        h["X-Cliente"] = str(cliente.id)
    return h


@pytest.mark.anyio
async def test_administradora_ve_todos_e_troca_de_cliente(client, db_session):
    leticia, admin = await _cliente(db_session, "Advogada Letícia Barros", "leticia-barros", "juridico",
                                    "admin@example.com", role="admin")
    rafa, _ = await _cliente(db_session, "Rafaela Diniz", "rafaela-diniz", "estetica", "rafa@example.com", ativo=False)

    eu = (await client.get("/auth/eu", headers=_h(admin))).json()
    assert eu["admin"] is True and eu["cliente"]["slug"] == "leticia-barros"
    assert {c["slug"] for c in eu["clientes"]} == {"leticia-barros", "rafaela-diniz"}

    guia = (await client.get("/criacao/guia", headers=_h(admin, rafa))).json()
    assert guia["nicho"] == "estetica"
    assert (await client.get("/auth/eu", headers=_h(admin, rafa))).json()["cliente"]["slug"] == "rafaela-diniz"


@pytest.mark.anyio
async def test_cliente_comum_nao_entra_em_outra_conta(client, db_session):
    leticia, _ = await _cliente(db_session, "Letícia", "leticia-barros", "juridico", "l@example.com")
    _, rafa = await _cliente(db_session, "Rafaela Diniz", "rafaela-diniz", "estetica", "rafa@example.com")

    assert (await client.get("/criacao/guia", headers=_h(rafa, leticia))).status_code == 403
    eu = (await client.get("/auth/eu", headers=_h(rafa))).json()
    assert eu["admin"] is False and [c["slug"] for c in eu["clientes"]] == ["rafaela-diniz"]


@pytest.mark.anyio
async def test_cliente_inexistente_da_404_e_troca_de_senha_vale_mesmo_vendo_outro_cliente(client, db_session):
    _, admin = await _cliente(db_session, "Letícia", "leticia-barros", "juridico", "admin@example.com", role="admin")
    rafa, _ = await _cliente(db_session, "Rafaela Diniz", "rafaela-diniz", "estetica", "rafa@example.com")
    admin_h, rafa_h = _h(admin), _h(admin, rafa)
    h = {**admin_h, "X-Cliente": "00000000-0000-0000-0000-000000000000"}
    assert (await client.get("/criacao/guia", headers=h)).status_code == 404

    resp = await client.post("/auth/trocar-senha", headers=rafa_h,
                             json={"senha_atual": "senha-123", "senha_nova": "outra-senha-456"})
    assert resp.status_code == 200
    admin_id, rafa_id = admin.id, rafa.id
    db_session.expire_all()
    salvo = (await db_session.execute(select(User).where(User.id == admin_id))).scalar_one()
    assert verify_password("outra-senha-456", salvo.hashed_password) and salvo.tenant_id != rafa_id


@pytest.mark.anyio
async def test_cliente_novo_entra_vazio_sem_os_estilos_da_leticia(client, db_session):
    _, leticia = await _cliente(db_session, "Letícia", "leticia-barros", "juridico", "l@example.com")
    _, rafa = await _cliente(db_session, "Rafaela Diniz", "rafaela-diniz", "estetica", "rafa@example.com")
    h_rafa, h_leticia = _h(rafa), _h(leticia)
    from app.criacao.estudio import Estudio
    from app.main import app
    from app.routers.criacao import get_estudio
    from tests.test_criacao import DesenhistaFalso, IAFalsa
    app.dependency_overrides[get_estudio] = lambda: Estudio(IAFalsa([]), None, None, DesenhistaFalso(), "media", "x")

    assert (await client.get("/criacao/estilos", headers=h_rafa)).json() == []
    assert (await client.get("/criacao/guia", headers=h_rafa)).json()["estilos"] == []
    assert (await client.get("/criacao/estilos/manchete_foto/previa", headers=h_rafa)).status_code == 404
    resp = await client.post("/criacao/rascunho", headers=h_rafa, json={"tema": "melasma", "estilo": "manchete_foto"})
    assert resp.status_code == 422
    for rota in ("/content", "/pautas", "/calendario", "/criacao/assuntos", "/email/contacts"):
        assert (await client.get(rota, headers=h_rafa)).json() == [], rota

    assert len((await client.get("/criacao/estilos", headers=h_leticia)).json()) > 20  # a Letícia segue com todos
    app.dependency_overrides.pop(get_estudio)


def test_datas_de_outro_ramo_sao_so_feriados():
    from datetime import date

    from app.integrations.brasil import Feriado
    from app.services.datas_editoriais import datas_do_periodo

    natal = [Feriado(date(2026, 12, 25), "Natal")]
    outras = datas_do_periodo(date(2026, 12, 1), date(2026, 12, 31), natal, juridico=False)
    assert [(d.nome, d.ideia) for d in outras] == [("Natal", "")]
    assert len(datas_do_periodo(date(2026, 12, 1), date(2026, 12, 31), natal)) == 3


@pytest.mark.anyio
async def test_cada_login_le_e_grava_so_a_propria_marca(client, db_session):
    leticia, _ = await _cliente(db_session, "Letícia", "leticia-barros", "juridico", "l@example.com")
    _, rafa = await _cliente(db_session, "Rafaela Diniz", "rafaela-diniz", "estetica", "rafa@example.com")
    h_rafa = _h(rafa)
    h_invasao = _h(rafa, leticia)
    leticia_id = leticia.id

    r = await client.put("/marca", headers=h_rafa, json={
        "voz": {"principios": ["Sincera"], "areas": ["Pele"]},
        "identidade_visual": {"cores": {"vinho": "#6E3B47"}}})
    assert r.status_code == 200 and r.json()["cliente"]["slug"] == "rafaela-diniz"
    r = await client.put("/marca", headers=h_rafa, json={"voz": {"areas": ["Pele", "Corpo"]}})
    assert r.json()["voz"] == {"principios": ["Sincera"], "areas": ["Pele", "Corpo"]}  # só a chave enviada muda
    assert (await client.get("/marca", headers=h_rafa)).json()["identidade_visual"]["cores"]["vinho"] == "#6E3B47"

    assert (await client.put("/marca", headers=h_invasao, json={"voz": {"x": 1}})).status_code == 403
    db_session.expire_all()
    cfg = (await db_session.execute(select(TenantConfig).where(TenantConfig.tenant_id == leticia_id))).scalar_one()
    assert cfg.voz == {}  # a marca da Letícia não foi tocada
