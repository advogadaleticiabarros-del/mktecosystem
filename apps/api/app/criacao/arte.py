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
from jinja2.sandbox import ImmutableSandboxedEnvironment
from markupsafe import Markup, escape

from app.criacao.estilos import obter
from app.criacao.tipos import Estilo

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
# Modelo da conta (enviado pelo projeto do cliente): roda em caixa de areia, sem acesso ao servidor.
_sandbox = ImmutableSandboxedEnvironment(autoescape=True)
_sandbox.filters["enfase"] = _enfase
_PRONTO = "<script>document.fonts.ready.then(function(){document.body.setAttribute('data-ok','')})</script>"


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


@lru_cache(maxsize=8)
def _logo_local(arquivo: str) -> str:
    """Logotipo guardado em app/assets, reduzido a 320 px e embutido (a arte não depende de internet)."""
    from PIL import Image

    caminho = (AQUI.parent / "assets" / arquivo).resolve()
    if caminho.parent != (AQUI.parent / "assets").resolve() or not caminho.is_file():
        return ""
    img = Image.open(caminho).convert("RGBA")
    img = img.crop(img.getbbox() or (0, 0, img.width, img.height))
    img.thumbnail((320, 320))
    saida = io.BytesIO()
    img.save(saida, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(saida.getvalue()).decode()


def logo_da_marca(valor: str | None) -> str:
    """`marca.logo` do cliente: endereço da web vale como está; nome de arquivo vira imagem embutida."""
    if not valor:
        return ""
    if valor.startswith(("http://", "https://", "data:image/")):
        return valor
    return _logo_local(valor)


def montar_html(estilo_id: "str | Estilo", textos: dict, marca: dict, foto_url: str | None = None,
                foco: str = "50% 40%", extras: list[str] | tuple = ()) -> str:
    estilo = estilo_id if isinstance(estilo_id, Estilo) else obter(estilo_id)
    largura, altura = estilo.tamanho
    modelo = _sandbox.from_string(estilo.html) if estilo.html else _env.get_template(f"{estilo.id}.html")
    html = modelo.render(
        W=largura, H=altura, N=estilo.paginas,
        t={c.nome: textos.get(c.nome, "") for c in estilo.campos},
        marca={"nome": marca.get("nome", ""), "registro": marca.get("registro", ""), "area": marca.get("area", ""),
               "retrato": foto_leve(marca.get("retrato")) or "", "logo": logo_da_marca(marca.get("logo"))},
        foto=foto_leve(foto_url) if estilo.usa_foto else None,
        # carrossel: as outras fotos escolhidas (miolo); sem elas o modelo repete a da capa
        extras=[foto_leve(u) for u in extras if u] if estilo.usa_foto else [],
        foco=foco,
        fontes_css=Markup(_fontes_css()),
        grao_claro=_ruido(".25"),
        grao_escuro=_ruido(".9"),
    )
    if estilo.html and "data-ok" not in html:  # o desenhista espera body[data-ok]; o modelo da conta pode não marcar
        html = html.replace("</body>", _PRONTO + "</body>") if "</body>" in html else html + _PRONTO
    return html


def caminhos_das_paginas(caminho_saida: Path, paginas: int) -> list[Path]:
    """Uma imagem: o próprio caminho. Carrossel: <nome>-01.jpg, <nome>-02.jpg..."""
    if paginas <= 1:
        return [caminho_saida]
    return [caminho_saida.with_name(f"{caminho_saida.stem}-{i:02d}{caminho_saida.suffix}") for i in range(1, paginas + 1)]


def _acabamento(largura: int, altura: int):
    """As faixas douradas de cima e de baixo, na medida da arte (feed ou vertical)."""
    from PIL import Image

    base = Image.open(ACABAMENTO).convert("RGBA")
    if altura == ALTURA:
        return base.resize((largura, altura))
    faixa = round(18 * ALTURA / base.height)  # 18 px no arquivo de 1350 px: a mesma espessura do feed
    topo = base.crop((0, 0, base.width, 18)).resize((largura, faixa))
    pe = base.crop((0, base.height - 18, base.width, base.height)).resize((largura, faixa))
    saida = Image.new("RGBA", (largura, altura), (0, 0, 0, 0))
    saida.paste(topo, (0, 0))
    saida.paste(pe, (0, altura - faixa))
    return saida


class Desenhista(Protocol):
    async def desenhar(self, html: str, caminho_saida: Path, largura: int = LARGURA, altura: int = ALTURA,
                       paginas: int = 1, acabamento: bool = True) -> list[Path]: ...


class DesenhistaPlaywright:
    async def desenhar(self, html: str, caminho_saida: Path, largura: int = LARGURA, altura: int = ALTURA,
                       paginas: int = 1, acabamento: bool = True) -> list[Path]:
        """Fotografa a arte. No carrossel a arte é uma faixa larga com as páginas lado a lado, cortada aqui."""
        from PIL import Image
        from playwright.async_api import async_playwright

        async with async_playwright() as p:
            navegador = await p.chromium.launch()
            try:
                pagina = await navegador.new_page(viewport={"width": largura * paginas, "height": altura})
                await pagina.set_content(html, wait_until="networkidle", timeout=60000)
                await pagina.wait_for_selector("body[data-ok]", state="attached", timeout=60000)
                bruto = await pagina.screenshot(clip={"x": 0, "y": 0, "width": largura * paginas, "height": altura})
            finally:
                await navegador.close()
        faixa = Image.open(io.BytesIO(bruto)).convert("RGBA")
        moldura = _acabamento(largura, altura) if acabamento else None
        destinos = caminhos_das_paginas(Path(caminho_saida), paginas)
        for i, destino in enumerate(destinos):
            pedaco = faixa.crop((i * largura, 0, (i + 1) * largura, altura))
            if moldura is not None:
                pedaco = Image.alpha_composite(pedaco, moldura)
            pedaco.convert("RGB").save(destino, "JPEG", quality=90)
        return destinos
