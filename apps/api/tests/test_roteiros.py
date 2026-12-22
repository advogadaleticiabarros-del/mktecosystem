"""Roteiros: roteiro e copy de cada Reels do editorial, por conta, com status de aprovação."""
import pytest

from app.core.security import create_access_token, hash_password
from app.models.tenant import Tenant
from app.models.user import User

ROTEIRO = {
    "data": "2027-01-02", "hora": "19:00", "serie": "mito-ou-lei", "titulo": "Gritar com funcionário é jeito do chefe",
    "veredito": "mito", "capa": "Gritar na frente de todos é só jeito do chefe?",
    "gancho": "Seu chefe grita com você na frente da equipe. Isso é só o jeito dele?",
    "cenas": [{"tempo": "0-3s", "tela": "Afirmação na roleta", "fala": "Mito ou lei?"},
              {"tempo": "3-12s", "tela": "Carimbo MITO", "fala": "Mito. Humilhar em público pode ser assédio moral."}],
    "fechamento": "Leia a legenda e mande para quem passa por isso.",
    "legenda": "Texto da legenda.\n\n#assediomoral #direitotrabalhista",
    "primeiro_comentario": "📚 Base legal: CLT, art. 483, e.\n💬 Já viu isso acontecer?",
    "base_legal": "CLT, art. 483, e", "quem_grava": "motor", "duracao": "25s", "observacoes": "",
}


async def _login(db_session, slug):
    tenant = Tenant(nome=slug, slug=slug, nicho="advocacia")
    db_session.add(tenant)
    await db_session.flush()
    user = User(tenant_id=tenant.id, email=f"{slug}@ex.com", nome=slug, hashed_password=hash_password("s"), role="owner")
    db_session.add(user)
    await db_session.commit()
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


@pytest.mark.anyio
async def test_roteiro_novo_comeca_em_rascunho_e_a_lista_segue_a_data(client, db_session):
    a = await _login(db_session, "cliente-a")
    r = await client.put("/roteiros/2027-01-02-gritar", headers=a, json=ROTEIRO)
    assert r.status_code == 200, r.text
    assert r.json() == {"codigo": "2027-01-02-gritar", "status": "rascunho", **ROTEIRO}

    await client.put("/roteiros/2027-01-03-ferias", headers=a, json={**ROTEIRO, "data": "2027-01-03", "hora": "15:30",
                                                                      "serie": "domingo-com-a-dra", "veredito": ""})
    await client.put("/roteiros/2027-01-01-antes", headers=a, json={**ROTEIRO, "data": "2027-01-01"})
    lista = (await client.get("/roteiros", headers=a)).json()
    assert [i["codigo"] for i in lista] == ["2027-01-01-antes", "2027-01-02-gritar", "2027-01-03-ferias"]

    # Filtro por período (inclusivo nas duas pontas).
    r = await client.get("/roteiros", headers=a, params={"de": "2027-01-02", "ate": "2027-01-02"})
    assert [i["codigo"] for i in r.json()] == ["2027-01-02-gritar"]


@pytest.mark.anyio
async def test_status_muda_pela_tela_e_volta_a_rascunho_se_o_texto_mudar(client, db_session):
    a = await _login(db_session, "cliente-a")
    rota = "/roteiros/2027-01-02-gritar"
    await client.put(rota, headers=a, json=ROTEIRO)

    r = await client.patch(f"{rota}/status", headers=a, json={"status": "aprovado"})
    assert r.status_code == 200 and r.json()["status"] == "aprovado"
    assert (await client.patch(f"{rota}/status", headers=a, json={"status": "qualquer"})).status_code == 422

    # Gravar o mesmo texto não tira a aprovação; mudar o texto tira (o aprovado tem que ser o que vai ao ar).
    assert (await client.put(rota, headers=a, json=ROTEIRO)).json()["status"] == "aprovado"
    assert (await client.put(rota, headers=a, json={**ROTEIRO, "gancho": "Outro"})).json()["status"] == "rascunho"


@pytest.mark.anyio
async def test_regras_da_meta_e_isolamento_por_cliente(client, db_session):
    a, b = await _login(db_session, "cliente-a"), await _login(db_session, "cliente-b")
    rota = "/roteiros/2027-01-02-gritar"

    seis = ROTEIRO["legenda"] + " #um #dois #tres #quatro"
    r = await client.put(rota, headers=a, json={**ROTEIRO, "legenda": seis})
    assert r.status_code == 422 and "hashtags" in r.text
    assert (await client.put(rota, headers=a, json={**ROTEIRO, "cenas": []})).status_code == 422
    assert (await client.put(rota, headers=a, json={**ROTEIRO, "hora": "7h"})).status_code == 422
    assert (await client.put("/roteiros/com espaço", headers=a, json=ROTEIRO)).status_code in (404, 422)

    await client.put(rota, headers=a, json=ROTEIRO)
    assert (await client.get("/roteiros")).status_code == 401
    assert (await client.get("/roteiros", headers=b)).json() == []
    assert (await client.patch(f"{rota}/status", headers=b, json={"status": "aprovado"})).status_code == 404
    assert (await client.delete(rota, headers=b)).status_code == 404

    assert (await client.delete(rota, headers=a)).status_code == 204
    assert (await client.get("/roteiros", headers=a)).json() == []
