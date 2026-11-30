"""Transforma estilo + textos + marca + foto numa arte 1080×1440 em JPG.

`montar_html(...)` é puro (testável sem navegador). `DesenhistaPlaywright` fotografa o
HTML e aplica as faixas douradas de topo e rodapé (marca de todas as peças).
Fontes locais (SIL OFL) embutidas no HTML: a arte sai igual com ou sem internet.
"""
import base64
import io
import re
from functools import lru_cache
from pathlib import Path
from typing import Protocol
from urllib.parse import urlparse

from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup, escape

from app.criacao.estilos import obter

AQUI = Path(__file__).parent
FONTES = AQUI / "fontes"
ACABAMENTO = AQUI.parent / "assets" / "acabamento-dourado.png"
LARGURA, ALTURA = 1080, 1440

_FAMILIAS = [("EB Garamond", "eb-garamond"), ("Inter", "inter"), ("Playfair Display", "playfair-display")]


def _enfase(texto) -> Markup:
    """Escapa o texto e transforma *trecho* em itálico."""
    seguro = str(escape(texto or ""))
    return Markup(re.sub(r"\*([^*]+)\*", r"<i>\1</i>", seguro))


_env = Environment(loader=FileSystemLoader(str(AQUI / "modelos")), autoescape=select_autoescape(["html"]))
_env.filters["enfase"] = _enfase


@lru_cache(maxsize=1)
def _fontes_css() -> str:
    regras = []
    for familia, arquivo in _FAMILIAS:
        for estilo in ("normal", "italic"):
            dados = base64.b64encode((FONTES / f"{arquivo}-{estilo}-latin.woff2").read_bytes()).decode()
            regras.append(f"@font-face{{font-family:'{familia}';font-style:{estilo};font-weight:300 900;"
                          f"src:url(data:font/woff2;base64,{dados}) format('woff2')}}")
    return "\n".join(regras)


def _ruido(cor: str) -> str:
    return ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='900' height='900'%3E%3Cfilter id='n'%3E"
            "%3CfeTurbulence type='fractalNoise' baseFrequency='.95' numOctaves='3' stitchTiles='stitch'/%3E"
            f"%3CfeColorMatrix values='0 0 0 0 {cor} 0 0 0 0 {cor} 0 0 0 0 {cor} 0 0 0 .9 0'/%3E%3C/filter%3E"
            "%3Crect width='900' height='900' filter='url(%23n)'/%3E%3C/svg%3E")


def foto_leve(url: str | None) -> str | None:
    """Pede ao Pexels a versão de 1400 px em vez do original (dezenas de MB)."""
    if not url:
        return None
    if urlparse(url).netloc.endswith("pexels.com") and "?" not in url:
        return url + "?auto=compress&cs=tinysrgb&w=1400"
    return url


def montar_html(estilo_id: str, textos: dict, marca: dict, foto_url: str | None = None,
                foco: str = "50% 40%") -> str:
    estilo = obter(estilo_id)
    return _env.get_template(f"{estilo.id}.html").render(
        t={c.nome: textos.get(c.nome, "") for c in estilo.campos},
        marca={"nome": marca.get("nome", ""), "registro": marca.get("registro", ""), "area": marca.get("area", "")},
        foto=foto_leve(foto_url) if estilo.usa_foto else None,
        foco=foco,
        fontes_css=Markup(_fontes_css()),
        grao_claro=_ruido(".25"),
        grao_escuro=_ruido(".9"),
    )


class Desenhista(Protocol):
    async def desenhar(self, html: str, caminho_saida: Path) -> None: ...


class DesenhistaPlaywright:
    async def desenhar(self, html: str, caminho_saida: Path) -> None:
        from PIL import Image
        from playwright.async_api import async_playwright

        async with async_playwright() as p:
            navegador = await p.chromium.launch()
            try:
                pagina = await navegador.new_page(viewport={"width": LARGURA, "height": ALTURA})
                await pagina.set_content(html, wait_until="networkidle", timeout=60000)
                await pagina.wait_for_selector("body[data-ok]", state="attached", timeout=60000)
                bruto = await pagina.screenshot(clip={"x": 0, "y": 0, "width": LARGURA, "height": ALTURA})
            finally:
                await navegador.close()
        imagem = Image.open(io.BytesIO(bruto)).convert("RGBA")
        acabamento = Image.open(ACABAMENTO).convert("RGBA").resize((LARGURA, ALTURA))
        Image.alpha_composite(imagem, acabamento).convert("RGB").save(caminho_saida, "JPEG", quality=90)
