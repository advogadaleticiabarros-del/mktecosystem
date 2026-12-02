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
