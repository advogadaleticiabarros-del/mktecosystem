"""Aniversariantes: lógica de datas e leitura em lote (serviço) e rotas por cliente."""
from datetime import date

import pytest

from app.core.security import create_access_token, hash_password
from app.models.tenant import Tenant
from app.models.user import User
from app.services.aniversarios import completa, ler_lote, proxima_data


def test_proxima_data_ainda_este_ano_ou_no_proximo():
    hoje = date(2026, 12, 9)
    assert proxima_data(9, 12, hoje) == date(2026, 12, 9)
    assert proxima_data(25, 12, hoje) == date(2026, 12, 25)
    assert proxima_data(3, 1, hoje) == date(2027, 1, 3)


def test_29_de_fevereiro_vira_28_em_ano_comum():
    assert proxima_data(29, 2, date(2027, 1, 10)) == date(2027, 2, 28)
    assert proxima_data(29, 2, date(2028, 1, 10)) == date(2028, 2, 29)


def test_completa_anos_so_com_ano():
    assert completa(1990, date(2026, 12, 25)) == 36
    assert completa(None, date(2026, 12, 25)) is None


def test_ler_lote_aceita_varios_formatos_e_aponta_erros():
    texto = """
# comentário
Ana Souza | equipe | 12/03/1990 | (27) 99999-1111 | gosta de chocolate
Padaria Sol | Empresa | 05/08/2015
Carlos | cliente | 7/1 | carlos@ex.com
Sem data | equipe
Beto | fornecedor | 31/02
"""
    itens, erros = ler_lote(texto)
    assert [i["nome"] for i in itens] == ["Ana Souza", "Padaria Sol", "Carlos"]
    assert itens[0] == {
        "nome": "Ana Souza", "categoria": "equipe", "dia": 12, "mes": 3, "ano": 1990,
        "telefone": "(27) 99999-1111", "email": "", "observacao": "gosta de chocolate",
    }
    assert itens[1]["categoria"] == "empresa" and itens[1]["ano"] == 2015
    assert itens[2]["email"] == "carlos@ex.com" and itens[2]["ano"] is None
    assert len(erros) == 2
    assert "Sem data" in erros[0]
    assert "31/02" in erros[1]


async def _login(db_session, slug="cliente-a"):
    tenant = Tenant(nome=slug, slug=slug, nicho="estetica")
    db_session.add(tenant)
    await db_session.flush()
    user = User(tenant_id=tenant.id, email=f"{slug}@ex.com", nome=slug, hashed_password=hash_password("s"), role="owner")
    db_session.add(user)
    await db_session.commit()
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


@pytest.mark.anyio
async def test_rotas_crud_importar_e_isolamento_por_cliente(client, db_session):
    a = await _login(db_session, "cliente-a")
    b = await _login(db_session, "cliente-b")

    r = await client.post("/aniversariantes", headers=a, json={"nome": "Ana", "categoria": "equipe", "dia": 12, "mes": 3, "ano": 1990})
    assert r.status_code == 201, r.text
    ana = r.json()
    assert ana["dias"] >= 0 and ana["proxima"]

    r = await client.post("/aniversariantes", headers=a, json={"nome": "X", "categoria": "equipe", "dia": 31, "mes": 2})
    assert r.status_code == 422

    r = await client.post("/aniversariantes/importar", headers=a, json={"texto": "Bia | cliente | 1/1\nAna | equipe | 12/03/1990\nlixo"})
    corpo = r.json()
    assert corpo["criados"] == 1 and corpo["repetidos"] == 1 and len(corpo["erros"]) == 1

    lista = (await client.get("/aniversariantes", headers=a)).json()
    assert {p["nome"] for p in lista} == {"Ana", "Bia"}
    assert lista == sorted(lista, key=lambda p: p["dias"])

    # Outro cliente não vê nem mexe nos aniversariantes do primeiro.
    assert (await client.get("/aniversariantes", headers=b)).json() == []
    assert (await client.delete(f"/aniversariantes/{ana['id']}", headers=b)).status_code == 404

    r = await client.put(f"/aniversariantes/{ana['id']}", headers=a, json={"nome": "Ana Souza", "categoria": "equipe", "dia": 13, "mes": 3, "ano": 1990, "telefone": "27999991111"})
    assert r.json()["nome"] == "Ana Souza" and r.json()["dia"] == 13
    assert (await client.delete(f"/aniversariantes/{ana['id']}", headers=a)).status_code == 204
    assert len((await client.get("/aniversariantes", headers=a)).json()) == 1
