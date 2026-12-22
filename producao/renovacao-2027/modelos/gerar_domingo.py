"""Capa Domingo com a Dra., paleta 2027 (21/12/2026). Histórico: v2 "horrível" (recorte cortado nos joelhos); v3 em
quadro de galeria 3D ("é brega"); v4 = capa de revista: foto inteira dela, sem recorte, sem filtro e sem moldura,
esmaecendo no papel, com o gancho do assunto no alto e o botão Assista em café.

Uso: python gerar_domingo.py  →  pecas/estilo-domingo-capa-<VERSAO>.jpg (aborta se já existir)"""
from pathlib import Path

from playwright.sync_api import sync_playwright

from gerar_estilos import CAFE, FAIXA, OURO_ESC, RETRATO, SAIDA, pagina

VERSAO = "v4"  # 21/12/2026: sem quadro ("é brega"); capa de revista, foto inteira esmaecendo no papel, sem recorte

MIOLO = f"""
<style>
.janela{{opacity:.30!important;filter:sepia(.45) saturate(1.2)}}
.capa-foto{{position:absolute;left:0;top:470px;width:1080px;height:1440px;z-index:4;
  -webkit-mask:linear-gradient(180deg,transparent 0,#000 230px,#000 840px,transparent 1000px);
  mask:linear-gradient(180deg,transparent 0,#000 230px,#000 840px,transparent 1000px)}}
.capa-foto img{{width:100%;height:100%;object-fit:cover;object-position:50% 0;display:block}}
</style>
<div class=a style="left:96px;right:96px;top:298px;display:flex;justify-content:space-between;z-index:10"><span class=k style="color:{CAFE}">Domingo com a Dra.</span><span class=k>Hoje · 15h30</span></div>
<div class=a style="left:96px;right:96px;top:340px;height:9px;border-top:2px solid #B8923F;border-bottom:2px solid #B8923F;z-index:10"></div>
<div class='a ser' style="left:96px;top:384px;width:900px;font:500 118px/1.0 'EB Garamond';letter-spacing:-.015em;z-index:10">O que entra na <i class=ouro style="font-weight:500">sua rescisão?</i></div>
<div class=capa-foto><img src="{RETRATO('estudio-claro-cadeira.jpg')}"></div>
<div class=a style="left:96px;top:1480px;z-index:10;font:italic 400 40px/1.2 'EB Garamond'">Antes de assinar, <span style="color:{OURO_ESC}">eu explico.</span></div>
<div class=a style="left:96px;right:96px;top:1568px;display:flex;justify-content:space-between;align-items:center;z-index:10">
  <span class=ass>Letícia Barros · OAB/ES 39.948</span>
  <span style="background:{CAFE};padding:16px 30px;font:600 24px/1 'Libre Franklin';letter-spacing:.16em"><span class=ouro-cl>▶ ASSISTA</span></span></div>
"""

HTML = pagina(1080, 1920, "#F7F0E2", "janela", MIOLO, faixas=(240, 1664))


def main():
    from PIL import Image
    alvo = SAIDA / f"estilo-domingo-capa-{VERSAO}.jpg"
    if alvo.exists():
        raise SystemExit(f"{alvo.name} já existe: suba VERSAO para não sobrescrever")
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        arq = SAIDA / "_domingo.html"
        arq.write_text(HTML, encoding="utf-8")
        pg.goto(arq.as_uri())
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(700)
        png = SAIDA / "_domingo.png"
        pg.screenshot(path=str(png))
        Image.open(png).convert("RGB").save(alvo, quality=93)
        png.unlink(); arq.unlink()
        b.close()
    print("ok", alvo.name)


if __name__ == "__main__":
    main()
