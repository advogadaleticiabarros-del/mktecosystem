"""Vozes e efeitos: biblioteca de áudio por conta, que só toca com login."""
import pytest

from app.core.security import create_access_token, hash_password
from app.models.tenant import Tenant
from app.models.user import User

OGG = b"OggS" + b"0" * 500
MP3 = b"ID3" + b"0" * 500
FICHA = {"tipo": "efeito", "nome": "Whoosh", "categoria": "Transição", "quando_usar": "Troca de cena.",
         "credito": "qubodup (Freesound)", "licenca": "CC0", "fonte": "https://freesound.org/s/60013/"}


async def _login(db_session, slug):
    tenant = Tenant(nome=slug, slug=slug, nicho="software")
    db_session.add(tenant)
    await db_session.flush()
    user = User(tenant_id=tenant.id, email=f"{slug}@ex.com", nome=slug, hashed_password=hash_password("s"), role="owner")
    db_session.add(user)
    await db_session.commit()
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


@pytest.mark.anyio
async def test_biblioteca_audio_e_isolamento_por_cliente(client, db_session):
    a, b = await _login(db_session, "cliente-a"), await _login(db_session, "cliente-b")
    r = await client.put("/sons/whoosh", headers=a, json=FICHA)
    assert r.status_code == 200, r.text
    assert r.json() == {"codigo": "whoosh", "tem_audio": False, **FICHA}
    assert (await client.put("/sons/whoosh/audio", headers=a, files={"arquivo": ("w.ogg", OGG)})).status_code == 204

    await client.put("/sons/thalita", headers=a, json={**FICHA, "tipo": "voz", "nome": "Thalita", "categoria": "Voz"})
    await client.put("/sons/thalita/audio", headers=a, files={"arquivo": ("t.mp3", MP3)})
    lista = (await client.get("/sons", headers=a)).json()
    assert [(s["tipo"], s["nome"], s["tem_audio"]) for s in lista] == [("voz", "Thalita", True), ("efeito", "Whoosh", True)]

    r = await client.get("/sons/whoosh/audio", headers=a)
    assert r.content == OGG and r.headers["content-type"] == "audio/ogg" and "no-store" in r.headers["cache-control"]
    assert (await client.get("/sons/thalita/audio", headers=a)).headers["content-type"] == "audio/mpeg"

    assert (await client.get("/sons/whoosh/audio")).status_code == 401
    assert (await client.get("/sons", headers=b)).json() == []
    assert (await client.get("/sons/whoosh/audio", headers=b)).status_code == 404
    assert (await client.delete("/sons/whoosh", headers=b)).status_code == 404
    assert (await client.delete("/sons/whoosh", headers=a)).status_code == 204


@pytest.mark.anyio
async def test_recusa_fonte_perigosa_e_arquivo_que_nao_e_audio(client, db_session):
    a = await _login(db_session, "cliente-a")
    assert (await client.put("/sons/x", headers=a, json={**FICHA, "fonte": "javascript:alert(1)"})).status_code == 422
    assert (await client.put("/sons/x", headers=a, json={**FICHA, "tipo": "musica"})).status_code == 422
    assert (await client.put("/sons/x/audio", headers=a, files={"arquivo": ("a.ogg", OGG)})).status_code == 404
    await client.put("/sons/x", headers=a, json=FICHA)
    for ruim in (b"<html>", OGG + b"0" * 900_000):
        assert (await client.put("/sons/x/audio", headers=a, files={"arquivo": ("a.ogg", ruim)})).status_code == 422
