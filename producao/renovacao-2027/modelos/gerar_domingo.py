"""Capa Domingo com a Dra., paleta 2027, versão 3 (21/12/2026). A Jessica achou a v2 "horrível": recorte cortado nos
joelhos, quadro torto e título fraco. A v3 volta ao conceito aprovado em 10/11/2026 (foto INTEIRA dela sentada num
quadro dourado em 3D, sem recorte: recorte do cabelo foi reprovado) e aplica a pesquisa: gancho com o assunto,
alinhamento à esquerda, textura e luz reais, moldura de galeria com paspatur, café no botão.

Uso: python gerar_domingo.py  →  pecas/estilo-domingo-capa-v3.jpg"""
from pathlib import Path

from playwright.sync_api import sync_playwright

from gerar_estilos import CAFE, FAIXA, OURO_ESC, RETRATO, SAIDA, pagina

VERSAO = "v3"  # refeita antes da entrega: rosto maior e fundo mais quente
OURO3D = "linear-gradient(112deg,#7a5418 0%,#b88a32 22%,#f3dc98 38%,#a8792a 55%,#7a5418 72%,#e1c172 88%,#8a6420 100%)"

MIOLO = f"""
<style>
.janela{{opacity:.38!important;filter:sepia(.45) saturate(1.2)}}
.palco{{position:absolute;left:0;right:0;top:690px;height:820px;perspective:1700px;z-index:8}}
.jan{{position:absolute;left:300px;top:20px;width:640px;height:780px;transform:rotateY(-20deg) rotateX(3deg);transform-style:preserve-3d}}
.frente{{position:absolute;inset:0;padding:22px;background:{OURO3D};box-shadow:inset 0 0 0 2px rgba(255,240,200,.75),inset 0 0 0 9px rgba(122,84,24,.45)}}
.pp{{position:absolute;inset:22px;background:#FBF9F4;padding:26px;box-shadow:inset 0 2px 6px rgba(60,40,20,.25)}}
.pp .cx{{width:100%;height:100%;overflow:hidden;box-shadow:0 0 0 1px rgba(60,40,20,.25)}}
.pp img{{width:100%;height:100%;object-fit:cover;object-position:50% 30%;display:block;transform:scale(1.75);transform-origin:50% 26%}}
.vidro{{position:absolute;inset:22px;background:linear-gradient(118deg,rgba(255,255,255,.30) 0%,rgba(255,255,255,0) 32%,rgba(255,255,255,0) 72%,rgba(255,244,210,.16) 100%)}}
.lado{{position:absolute;top:0;right:-38px;width:38px;height:100%;background:linear-gradient(90deg,#8a6420,#4e360f);transform-origin:left;transform:rotateY(90deg)}}
.topo{{position:absolute;left:0;top:-38px;width:100%;height:38px;background:linear-gradient(0deg,#b88a32,#f3dc98);transform-origin:bottom;transform:rotateX(-90deg)}}
.sombra-q{{position:absolute;left:342px;top:750px;width:640px;height:780px;background:rgba(60,40,20,.38);filter:blur(28px);transform:skewX(-6deg) translateX(34px);z-index:6}}
</style>
<div class=a style="left:96px;right:96px;top:298px;display:flex;justify-content:space-between;z-index:10"><span class=k style="color:{CAFE}">Domingo com a Dra.</span><span class=k>Hoje · 15h30</span></div>
<div class=a style="left:96px;right:96px;top:340px;height:9px;border-top:2px solid #B8923F;border-bottom:2px solid #B8923F;z-index:10"></div>
<div class='a ser' style="left:96px;top:392px;width:900px;font:500 124px/1.0 'EB Garamond';letter-spacing:-.015em;z-index:10">O que entra na <i class=ouro style="font-weight:500">sua rescisão?</i></div>
<div class=sombra-q></div>
<div class=palco><div class=jan><div class=topo></div><div class=lado></div><div class=frente><div class=pp><div class=cx><img src="{RETRATO('estudio-claro-cadeira.jpg')}"></div></div><div class=vidro></div></div></div></div>
<div class=a style="left:96px;top:820px;width:190px;z-index:10">
  <div class=fio style="position:static;width:90px;margin-bottom:22px"></div>
  <div style="font:400 32px/1.35 'Libre Franklin'">Antes de assinar.</div>
  <div style="font:italic 400 34px/1.25 'EB Garamond';color:#6B5848;margin-top:16px">Eu explico.</div>
</div>
<div class=a style="left:96px;right:96px;top:1556px;display:flex;justify-content:space-between;align-items:center;z-index:10">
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
