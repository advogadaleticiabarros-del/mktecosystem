"""Formatos da Criação além do post único: carrossel (várias páginas), Story e capa de Reels (vertical, sem moldura)."""
from pathlib import Path

import pytest

from app.criacao import estilos as cat
from app.criacao.arte import caminhos_das_paginas, montar_html
from app.criacao.estudio import Estudio

MARCA = {"nome": "Letícia Barros", "registro": "OAB/ES 39.948", "area": "Direito do Trabalho", "retrato": "https://r/retrato.jpg"}


class DesenhistaQueAnota:
    def __init__(self) -> None:
        self.chamadas: list[dict] = []

    async def desenhar(self, html, caminho_saida, largura=1080, altura=1440, paginas=1, acabamento=True):
        self.chamadas.append({"largura": largura, "altura": altura, "paginas": paginas, "acabamento": acabamento,
                              "html": html})
        destinos = caminhos_das_paginas(Path(caminho_saida), paginas)
        for d in destinos:
            d.write_bytes(b"jpg")
        return destinos


def test_catalogo_tem_carrossel_story_e_capas():
    tipos = {e.tipo_peca for e in cat.ESTILOS.values()}
    assert {"estatico", "carrossel", "story", "capa_reels"} <= tipos
    for e in cat.ESTILOS.values():
        if e.tipo_peca == "carrossel":
            assert e.paginas >= 7, e.id
        if e.tipo_peca in ("story", "capa_reels"):
            assert e.formato == "vertical" and e.tamanho == (1080, 1920) and not e.acabamento, e.id


def test_carrossel_desenha_todas_as_paginas_lado_a_lado():
    e = cat.obter("car_v5")
    html = montar_html("car_v5", e.exemplo, MARCA, "https://f/capa.jpg", extras=["https://f/meio.jpg"])
    assert "width:7560px" in html.replace(" ", "")  # faixa de 7 páginas
    assert "https://f/meio.jpg" in html and "https://r/retrato.jpg" in html  # miolo e fecho com retrato real


@pytest.mark.anyio
async def test_estudio_devolve_todas_as_paginas_do_carrossel(tmp_path):
    d = DesenhistaQueAnota()
    estudio = Estudio(None, None, None, d, tmp_path, "https://api/media")
    arte = await estudio.desenhar_peca("car_v2", cat.obter("car_v2").exemplo, MARCA, "https://f/c.jpg")
    assert len(arte["imagens"]) == 7 and arte["imagem"] == arte["imagens"][0]
    assert arte["imagens"][6].endswith("-07.jpg")
    assert d.chamadas[0]["paginas"] == 7 and d.chamadas[0]["acabamento"] is False  # o V2 tem as próprias faixas


@pytest.mark.anyio
async def test_capa_de_reels_sai_vertical_e_sem_moldura(tmp_path):
    d = DesenhistaQueAnota()
    estudio = Estudio(None, None, None, d, tmp_path, "https://api/media")
    arte = await estudio.desenhar_peca("capa_textura", cat.obter("capa_textura").exemplo, MARCA)
    assert "imagens" not in arte
    assert (d.chamadas[0]["largura"], d.chamadas[0]["altura"], d.chamadas[0]["acabamento"]) == (1080, 1920, False)
