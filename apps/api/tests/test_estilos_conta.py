"""Modelos de arte da conta: cada cliente traz os seus; nada vai para o código nem para outra conta."""
from pathlib import Path

import pytest

from app.criacao.arte import montar_html
from app.criacao.estilos_conta import ErroModelo, estilo_de
from app.criacao.estudio import Estudio
from app.main import app
from app.routers.criacao import get_estudio
from tests.test_clientes import _cliente, _h

HTML = ("<html><body style='width:{{W}}px;height:{{H}}px'><h1>{{ t.titulo|enfase }}</h1>"
        "<p>{{ marca.nome }}</p></body></html>")
DEFINICAO = {"nome": "Frase clara", "formato": "feed45", "tipo_peca": "frase", "tema": "claro",
             "campos": [{"nome": "titulo", "rotulo": "Título", "limite": 60, "dica": "a frase"}],
             "exemplo": {"titulo": "Pele *respeitada*"}}


class Desenhista:
    def __init__(self):
        self.chamadas = []

    async def desenhar(self, html, caminho_saida, largura=1080, altura=1440, paginas=1, acabamento=True):
        self.chamadas.append({"html": html, "largura": largura, "altura": altura, "acabamento": acabamento})
        Path(caminho_saida).write_bytes(b"jpg")
        return [Path(caminho_saida)]


def test_modelo_da_conta_valida_e_desenha_4x5_sem_acabamento_da_advocacia():
    estilo = estilo_de("frase-clara", DEFINICAO, HTML)
    assert estilo.tamanho == (1080, 1350) and estilo.acabamento is False
    html = montar_html(estilo, {"titulo": "Pele *respeitada*"}, {"nome": "Estúdio Exemplo"})
    assert "<i>respeitada</i>" in html and "height:1350px" in html and "data-ok" in html
    with pytest.raises(ErroModelo):
        estilo_de("manchete_foto", DEFINICAO, HTML)  # id de modelo do código
    with pytest.raises(ErroModelo):
        estilo_de("x-carrossel", {**DEFINICAO, "tipo_peca": "carrossel", "paginas": 1}, HTML)


def test_modelo_roda_em_caixa_de_areia():
    malicioso = estilo_de("mal", DEFINICAO, "{{ t.__class__.__mro__[1].__subclasses__() }}")
    with pytest.raises(Exception):
        montar_html(malicioso, {"titulo": "x"}, {})


@pytest.mark.anyio
async def test_cada_conta_ve_so_os_proprios_modelos_e_desenha_com_eles(client, db_session, tmp_path):
    _, outro = await _cliente(db_session, "Estúdio Exemplo", "estudio-exemplo", "estetica", "outro@example.com")
    _, leticia = await _cliente(db_session, "Letícia", "leticia-barros", "juridico", "l@example.com")
    desenhista = Desenhista()
    app.dependency_overrides[get_estudio] = lambda: Estudio(None, None, None, desenhista, tmp_path, "https://api/media")

    r = await client.put("/criacao/modelos/frase-clara", headers=_h(outro), json={"definicao": DEFINICAO, "html": HTML})
    assert r.status_code == 200 and r.json()["da_conta"] is True
    assert [e["id"] for e in (await client.get("/criacao/estilos", headers=_h(outro))).json()] == ["frase-clara"]
    assert "frase-clara" not in [e["id"] for e in (await client.get("/criacao/estilos", headers=_h(leticia))).json()]
    assert (await client.get("/criacao/estilos/frase-clara/previa", headers=_h(leticia))).status_code == 404

    previa = (await client.get("/criacao/estilos/frase-clara/previa", headers=_h(outro))).json()
    assert previa["imagem"].startswith("https://api/media/previa-frase-clara-")
    assert desenhista.chamadas[-1]["altura"] == 1350 and desenhista.chamadas[-1]["acabamento"] is False

    peca = (await client.post("/criacao/montar", headers=_h(outro), json={
        "tema": "Pele no verão", "estilo": "frase-clara", "textos": {"titulo": "Pele *respeitada*"},
        "legenda": "Legenda"})).json()
    assert peca["tipo"] == "frase" and "Estúdio Exemplo" in desenhista.chamadas[-1]["html"]

    assert (await client.delete("/criacao/modelos/frase-clara", headers=_h(leticia))).status_code == 404
    assert (await client.delete("/criacao/modelos/frase-clara", headers=_h(outro))).status_code == 204
