"""Story 1080x1920 para divulgar o artigo da greve do Transcol (pedido de 08/12/2026: "me de um storie com o link").
Claro, no visual do carrossel. Área livre entre y=1240 e y=1500 para a figurinha de link (postado à mão).
Uso (de apps/api): python ../../producao/carrosseis/2026-12-07-greve-transcol/story.py"""
import asyncio
import base64
import io
import sys
from pathlib import Path

from PIL import Image, ImageOps

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[2] / "apps" / "api"))
from app.services import render_criativo  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402


def uri(caminho, w, h, foco):
    im = ImageOps.fit(Image.open(caminho).convert("RGB"), (w * 2, h * 2), Image.LANCZOS, centering=foco)
    b = io.BytesIO(); im.save(b, "JPEG", quality=90)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def html() -> str:
    foto = uri(AQUI / "fotos" / "8988512.jpg", 1080, 1000, (0.45, 0.0))
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,700;1,600;1,700&family=Inter:wght@500;600;700;800&display=swap" rel="stylesheet">
<style>*{{margin:0;padding:0;box-sizing:border-box}}body{{width:1080px;height:1920px;overflow:hidden;font-family:Inter,sans-serif;background:#F4EEE3}}
.ouro{{background-image:linear-gradient(100deg,#5E4418 0%,#9C7A2E 22%,#C9A45A 38%,#7E5F24 55%,#B08A3A 75%,#5E4418 100%);-webkit-background-clip:text;background-clip:text;color:transparent}}
.brilho{{position:absolute;z-index:15;width:26px;height:26px}}
.brilho::before{{content:'';position:absolute;inset:0;background:#FFF6DA;clip-path:polygon(50% 0,58% 42%,100% 50%,58% 58%,50% 100%,42% 58%,0 50%,42% 42%);filter:drop-shadow(0 0 6px #FFE7A8) drop-shadow(0 0 14px #E9C878)}}
</style></head><body>
<img src="{foto}" style="position:absolute;left:0;top:0;width:1080px;height:1000px;object-fit:cover;-webkit-mask-image:linear-gradient(180deg,#000 55%,transparent 100%)">
<div style="position:absolute;left:0;right:0;top:0;height:420px;background:linear-gradient(180deg,rgba(35,30,26,.55),rgba(35,30,26,0))"></div>
<div style="position:absolute;inset:200px 38px 200px;border:1.5px solid rgba(143,112,50,.45);border-radius:6px;z-index:5"></div>
<div style="position:absolute;top:262px;left:84px;right:84px;display:flex;justify-content:space-between;z-index:20;font-size:22px;font-weight:700;letter-spacing:5px;text-transform:uppercase;color:#FAF6F0">
  <span>Letícia Barros · Advocacia</span><span style="color:#E9D398">Trabalhista</span></div>
<div style="position:absolute;left:84px;right:84px;top:880px;z-index:20">
  <div style="font-size:26px;font-weight:800;letter-spacing:5px;text-transform:uppercase;color:#8F7032">Greve do Transcol</div>
  <div style="font-family:'EB Garamond',serif;font-size:92px;font-weight:700;line-height:1.0;color:#231E1A;margin-top:18px">Não teve ônibus.<br>Nem Uber.</div>
  <div class="ouro" style="display:inline-block;font-family:'EB Garamond',serif;font-style:italic;font-size:96px;font-weight:700;line-height:1.0;margin-top:8px;padding-right:8px">Pode descontar o dia?</div>
  <div style="font-size:33px;line-height:1.45;color:#3D2B1F;margin-top:22px">A regra da CLT, o que pode evitar o desconto e as provas para guardar.</div>
</div>
<div style="position:absolute;left:0;right:0;top:1560px;text-align:center;z-index:20;font-size:30px;font-weight:800;letter-spacing:4px;text-transform:uppercase;color:#8F7032">&#8593; Toque no link e leia o artigo</div>
<div class="brilho" style="right:120px;top:930px"></div><div class="brilho" style="right:170px;top:870px;transform:scale(.6)"></div>
</body></html>"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=2)
        await pg.set_content(html(), wait_until="networkidle")
        await pg.evaluate("document.fonts.ready")
        im = Image.open(io.BytesIO(await pg.screenshot(type="png"))).convert("RGB").resize((1080, 1920), Image.LANCZOS)
        destino = AQUI / "paginas" / "story-greve-transcol.png"
        im.save(destino)
        render_criativo._aplicar_acabamento_dourado(str(destino))
        Image.open(destino).convert("RGB").save(destino.with_suffix(".jpg"), "JPEG", quality=93)
        destino.unlink()
        await b.close()
        print("ok", destino.with_suffix(".jpg"))


asyncio.run(main())
