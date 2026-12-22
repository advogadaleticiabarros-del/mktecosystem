import uuid

import httpx

from app.models.tenant import Tenant
from app.services import licenca_satelis as L


def test_estado_da_central():
    assert L.estado_da_central({"situacao": "ativo", "pode_gravar": True}) == (True, None)
    assert L.estado_da_central({"situacao": "atrasado", "pode_gravar": True}) == (True, None)
    assert L.estado_da_central({"situacao": "bloqueado", "pode_gravar": False, "aviso": "Atraso"}) == (False, "Atraso")
    assert L.estado_da_central({"situacao": "cancelado", "pode_gravar": False})[0] is False


def test_bloqueio_so_na_gravacao_e_nunca_da_admin():
    t = uuid.uuid4()
    L.BLOQUEADOS.clear()
    L.BLOQUEADOS[t] = "Atraso"
    assert L.bloqueio_de_gravacao(t, "user", "POST") == "Atraso"
    assert L.bloqueio_de_gravacao(t, "user", "GET") is None
    assert L.bloqueio_de_gravacao(t, "admin", "POST") is None
    assert L.bloqueio_de_gravacao(uuid.uuid4(), "user", "POST") is None
    L.BLOQUEADOS.clear()


async def test_sincronizar_mexe_so_em_quem_esta_na_central(db_session):
    a = Tenant(nome="A", slug="clinica-a", nicho="x", ativo=True)
    b = Tenant(nome="B", slug="fora", nicho="x", ativo=False)
    db_session.add_all([a, b])
    await db_session.commit()
    clientes = [{"endereco": "clinica-a", "situacao": "bloqueado", "pode_gravar": False, "aviso": "Atraso"},
                {"endereco": "nao-existe", "situacao": "ativo", "pode_gravar": True}]
    visto = {}

    def central(req: httpx.Request):
        visto["chave"] = req.headers.get("X-Licenca-Produto")
        return httpx.Response(200, json={"clientes": clientes})

    http = lambda h: httpx.AsyncClient(transport=httpx.MockTransport(h))  # noqa: E731
    env = {"SAAS_LICENCA_PRODUTO_CHAVE": "satp_teste"}
    assert await L.sincronizar(db_session, {}, http(central)) == {"central": "desligada"}
    assert await L.sincronizar(db_session, env, http(central)) == {"central": "ok", "clientes": 1, "bloqueados": 1}
    assert visto["chave"] == "satp_teste"
    await db_session.refresh(a)
    await db_session.refresh(b)
    assert (a.ativo, b.ativo) == (False, False)  # "fora" continua como estava
    assert L.BLOQUEADOS == {a.id: "Atraso"}

    def fora(req):
        raise httpx.ConnectError("sem rede")
    assert (await L.sincronizar(db_session, env, http(fora)))["central"] == "erro"
    assert L.BLOQUEADOS == {a.id: "Atraso"}  # fica a última cópia

    clientes[0] = {"endereco": "clinica-a", "situacao": "ativo", "pode_gravar": True}
    await L.sincronizar(db_session, env, http(central))
    await db_session.refresh(a)
    assert a.ativo is True and L.BLOQUEADOS == {}
