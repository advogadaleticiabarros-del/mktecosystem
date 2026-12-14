"""Inspirações: catálogo de estilos por conta, com prévia em vídeo que só abre com login."""
import pytest

from app.core.security import create_access_token, hash_password
from app.models.tenant import Tenant
from app.models.user import User

MP4 = b"\x00\x00\x00\x18ftypmp42" + b"0" * 2000
FICHA = {"nome": "Frase Digitada", "autor": "@perfil", "link": "https://www.instagram.com/reel/abc/", "filma": False,
         "fundo": "misto", "resumo": "A narração aparece escrita.", "tracos": ["Cursor", "Caixa na palavra"],
         "adaptacao": "Só com narração.", "cuidado": "Técnica sim, composição não."}


async def _login(db_session, slug):
    tenant = Tenant(nome=slug, slug=slug, nicho="software")
    db_session.add(tenant)
    await db_session.flush()
    user = User(tenant_id=tenant.id, email=f"{slug}@ex.com", nome=slug, hashed_password=hash_password("s"), role="owner")
    db_session.add(user)
    await db_session.commit()
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


@pytest.mark.anyio
async def test_catalogo_previa_e_isolamento_por_cliente(client, db_session):
    a, b = await _login(db_session, "cliente-a"), await _login(db_session, "cliente-b")
    rota = "/inspiracoes/DQK0uDpDG8_"

    assert (await client.put(f"{rota}/previa", headers=a, files={"arquivo": ("v.mp4", MP4)})).status_code == 404
    r = await client.put(rota, headers=a, json=FICHA)
    assert r.status_code == 200, r.text
    assert r.json() == {"codigo": "DQK0uDpDG8_", "tem_previa": False, **FICHA}
    assert (await client.get(f"{rota}/previa", headers=a)).status_code == 404

    assert (await client.put(f"{rota}/previa", headers=a, files={"arquivo": ("v.mp4", MP4)})).status_code == 204
    # Gravar a ficha de novo atualiza a mesma inspiração e mantém o vídeo.
    await client.put(rota, headers=a, json={**FICHA, "nome": "Novo nome"})
    lista = (await client.get("/inspiracoes", headers=a)).json()
    assert [(i["nome"], i["tem_previa"]) for i in lista] == [("Novo nome", True)]

    # As mais novas vêm primeiro.
    await client.put("/inspiracoes/outra", headers=a, json=FICHA)
    assert [i["codigo"] for i in (await client.get("/inspiracoes", headers=a)).json()] == ["outra", "DQK0uDpDG8_"]
    await client.delete("/inspiracoes/outra", headers=a)

    r = await client.get(f"{rota}/previa", headers=a)
    assert r.content == MP4 and r.headers["content-type"] == "video/mp4" and "no-store" in r.headers["cache-control"]

    # Sem login não abre; outro cliente não vê, não abre e não apaga.
    assert (await client.get(f"{rota}/previa")).status_code == 401
    assert (await client.get("/inspiracoes", headers=b)).json() == []
    assert (await client.get(f"{rota}/previa", headers=b)).status_code == 404
    assert (await client.delete(rota, headers=b)).status_code == 404

    assert (await client.delete(rota, headers=a)).status_code == 204
    assert (await client.get("/inspiracoes", headers=a)).json() == []


@pytest.mark.anyio
async def test_recusa_link_perigoso_e_arquivo_que_nao_e_mp4(client, db_session):
    a = await _login(db_session, "cliente-a")
    assert (await client.put("/inspiracoes/x", headers=a, json={**FICHA, "link": "javascript:alert(1)"})).status_code == 422
    await client.put("/inspiracoes/x", headers=a, json=FICHA)
    for ruim in (b"<html>", MP4 + b"0" * 900_000):
        assert (await client.put("/inspiracoes/x/previa", headers=a, files={"arquivo": ("v.mp4", ruim)})).status_code == 422
