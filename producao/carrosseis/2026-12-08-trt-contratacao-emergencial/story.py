"""Story 1080x1920 avisando que tem post novo de notícia no feed (pedido de 08/12/2026: "faça um storie tambem para
indicar que tem poste novo de noticia"). Sai pela API (sem figurinha de link), então a chamada é "veja no feed".
Uso (de apps/api): python ../../producao/carrosseis/2026-12-08-trt-contratacao-emergencial/story.py"""
import asyncio
import base64
import io
import sys
from pathlib import Path

from PIL import Image

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[2] / "apps" / "api"))
from app.services import render_criativo  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402


def capa() -> str:
    im = Image.open(AQUI / "paginas" / "trt-contratacao-1.jpg").convert("RGB")
    b = io.BytesIO()
    im.save(b, "JPEG", quality=90)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def html() -> str:
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,700;1,600;1,700&family=Inter:wght@500;600;700;800&display=swap" rel="stylesheet">
<style>*{{margin:0;padding:0;box-sizing:border-box}}body{{width:1080px;height:1920px;overflow:hidden;font-family:Inter,sans-serif;background:#231E1A}}
.ouro{{background:linear-gradient(100deg,#8E6E2E 0%,#D9BC74 18%,#FFF1C7 32%,#E2C77F 44%,#B8943F 58%,#F4E2AE 74%,#9C7B3A 100%);-webkit-background-clip:text;background-clip:text;color:transparent}}
.chip{{display:inline-flex;align-items:center;gap:18px;padding:18px 30px;border-radius:6px;font-size:30px;font-weight:800;letter-spacing:5px;text-transform:uppercase;color:#231E1A;
  background:linear-gradient(100deg,#B8943F,#F4E2AE 40%,#D9BC74 70%,#B8943F)}}
.pulso{{width:22px;height:22px;border-radius:50%;background:#8E2B1F;box-shadow:0 0 0 8px rgba(142,43,31,.25)}}
.brilho{{position:absolute;z-index:15;width:26px;height:26px}}
.brilho::before{{content:'';position:absolute;inset:0;background:#FFF6DA;clip-path:polygon(50% 0,58% 42%,100% 50%,58% 58%,50% 100%,42% 58%,0 50%,42% 42%);filter:drop-shadow(0 0 6px #FFE7A8) drop-shadow(0 0 14px #E9C878)}}
</style></head><body>
<div style="position:absolute;inset:200px 38px 200px;border:1.5px solid rgba(233,211,152,.35);border-radius:6px"></div>
<div style="position:absolute;top:262px;left:84px;right:84px;display:flex;justify-content:space-between;font-size:22px;font-weight:700;letter-spacing:5px;text-transform:uppercase;color:#E8DED1">
  <span>Letícia Barros · Advocacia</span><span style="color:#E9D398">Trabalhista</span></div>
<div style="position:absolute;left:84px;top:360px"><span class="chip"><span class="pulso"></span>Post novo · Notícia</span></div>
<div style="position:absolute;left:84px;right:84px;top:490px;font-family:'EB Garamond',serif;font-size:82px;font-weight:700;line-height:1.0;color:#FAF6F0">
  Greve do Transcol: <span class="ouro" style="font-style:italic">o que a Justiça decidiu hoje</span></div>
<img src="{capa()}" style="position:absolute;left:250px;top:800px;width:580px;height:773px;object-fit:cover;border-radius:6px;
  transform:rotate(-3deg);box-shadow:0 40px 80px rgba(0,0,0,.55),0 0 0 3px rgba(233,211,152,.6)">
<div class="brilho" style="right:200px;top:790px"></div><div class="brilho" style="right:240px;top:740px;transform:scale(.6)"></div>
<div style="position:absolute;left:0;right:0;top:1620px;text-align:center;font-size:32px;font-weight:800;letter-spacing:4px;text-transform:uppercase;color:#E9D398">Já está no feed &#8595;</div>
</body></html>"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=2)
        await pg.set_content(html(), wait_until="networkidle")
        await pg.evaluate("document.fonts.ready")
        im = Image.open(io.BytesIO(await pg.screenshot(type="png"))).convert("RGB").resize((1080, 1920), Image.LANCZOS)
        destino = AQUI / "paginas" / "story-trt-contratacao.png"
        im.save(destino)
        render_criativo._aplicar_acabamento_dourado(str(destino))
        Image.open(destino).convert("RGB").save(destino.with_suffix(".jpg"), "JPEG", quality=93)
        destino.unlink()
        await b.close()
        print("ok", destino.with_suffix(".jpg"))


asyncio.run(main())
