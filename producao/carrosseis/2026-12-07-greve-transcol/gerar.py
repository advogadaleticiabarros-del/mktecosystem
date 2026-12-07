"""Carrossel 6 páginas, capa clara: greve do Transcol na Grande Vitória (07/12/2026).

Pedido da Jessica: "a pergunta que mais recebi foi essa: pode descontar o dia se o patrão não
disponibilizou transporte nem mesmo Uber?". Os modelos do Orbit têm 7 páginas e capa escura,
por isso este gerador próprio: 1080x1440 (3:4), conteúdo crítico na faixa central de 1350,
papel claro predominando, café só como acento, dourado metálico, fecho com retrato real.

Uso (de apps/api): python ../../producao/carrosseis/2026-12-07-greve-transcol/gerar.py
"""
import asyncio
import base64
import io
import sys
from pathlib import Path

from PIL import Image, ImageOps

AQUI = Path(__file__).resolve().parent
API = AQUI.parents[2] / "apps" / "api"
sys.path.insert(0, str(API))
from app.services import render_criativo  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

RETRATO = API / "_saida_producao_1510" / "_retratos" / "estudio-claro-cadeira.jpg"
W, H = 1080, 1440


def uri(caminho: Path, w: int, h: int, foco=(0.5, 0.4)) -> str:
    im = ImageOps.fit(Image.open(caminho).convert("RGB"), (w * 2, h * 2), Image.LANCZOS, centering=foco)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def logo() -> str:
    return render_criativo._logo_data_uri()


CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1440px;overflow:hidden;font-family:'Inter',sans-serif;-webkit-font-smoothing:antialiased}
.s{position:absolute;inset:0;overflow:hidden}
.papel{background:#F4EEE3}
.papel::after{content:'';position:absolute;inset:0;pointer-events:none;opacity:.10;mix-blend-mode:multiply;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='g'><feTurbulence type='fractalNoise' baseFrequency='1.2' numOctaves='2' stitchTiles='stitch'/><feColorMatrix type='saturate' values='0'/></filter><rect width='100%25' height='100%25' filter='url(%23g)'/></svg>")}
.cafe{background:#231E1A}
.cafe::after{content:'';position:absolute;inset:0;pointer-events:none;opacity:.12;mix-blend-mode:overlay;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='g'><feTurbulence type='fractalNoise' baseFrequency='1.2' numOctaves='2' stitchTiles='stitch'/><feColorMatrix type='saturate' values='0'/></filter><rect width='100%25' height='100%25' filter='url(%23g)'/></svg>")}
.cab{position:absolute;top:100px;left:84px;right:84px;display:flex;justify-content:space-between;z-index:20;
  font-size:22px;font-weight:700;letter-spacing:4px;text-transform:uppercase;color:#3D2B1F}
.cafe .cab{color:#E8DED1}
.cab b{color:#8F7032;font-weight:700}
.cafe .cab b{color:#E9D398}
.rod{position:absolute;bottom:100px;left:84px;right:84px;display:flex;justify-content:space-between;z-index:20;
  font-size:23px;font-weight:600;color:#3D2B1F}
.cafe .rod{color:#E8DED1}
.rod .pg{letter-spacing:3px}
.g{font-family:'EB Garamond',serif}
.ouro{background:linear-gradient(100deg,#8E6E2E 0%,#D9BC74 18%,#FFF1C7 32%,#E2C77F 44%,#B8943F 58%,#F4E2AE 74%,#9C7B3A 100%);
  -webkit-background-clip:text;background-clip:text;color:transparent}
.papel .ouro{background-image:linear-gradient(100deg,#5E4418 0%,#9C7A2E 22%,#C9A45A 38%,#7E5F24 55%,#B08A3A 75%,#5E4418 100%);filter:drop-shadow(0 1px 0 rgba(255,246,218,.6))}
.fio{height:3px;width:120px;background:linear-gradient(90deg,#8E6E2E,#FFF1C7 35%,#C9A962 60%,#8E6E2E)}
.num{font-family:'EB Garamond',serif;font-size:40px;font-weight:700;color:#8F7032;letter-spacing:2px}
.cafe .num{color:#E9D398}
.fantasma{position:absolute;font-family:'EB Garamond',serif;font-weight:700;line-height:.8;z-index:1;color:rgba(143,112,50,.10)}
.cafe .fantasma{color:rgba(233,211,152,.07)}
.tit{font-family:'EB Garamond',serif;font-size:100px;font-weight:700;line-height:1.0;color:#231E1A;margin-top:18px;text-wrap:balance}
.cafe .tit{color:#FAF6F0}
.tit em{font-style:italic;font-weight:600}
.txt{font-size:39px;line-height:1.5;color:#3D2B1F;margin-top:34px;text-wrap:pretty}
.cafe .txt{color:#E8DED1}
.txt em{font-style:normal;font-weight:700;background:linear-gradient(transparent 60%,rgba(201,169,98,.5) 60%)}
.cafe .txt em{color:#FAF6F0;background:linear-gradient(transparent 62%,rgba(201,169,98,.45) 62%)}
.selos{margin-top:34px;display:flex;gap:14px;flex-wrap:wrap}
.selo{font-size:24px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:#231E1A;padding:10px 16px;border-radius:4px;
  background:linear-gradient(100deg,#B8943F,#F4E2AE 40%,#D9BC74 70%,#B8943F)}
.bloco{position:absolute;left:84px;right:84px;z-index:5}
.lista{margin-top:30px;font-size:35px;line-height:1.42;color:#3D2B1F}
.lista div{display:flex;gap:20px;margin-top:20px}
.lista i{flex:none;width:14px;height:14px;margin-top:15px;transform:rotate(45deg);background:linear-gradient(135deg,#8E6E2E,#FFF1C7,#B8943F)}
.check div{display:flex;gap:22px;margin-top:28px;font-size:38px;line-height:1.35;color:#231E1A}
.check span{flex:none;width:34px;height:34px;margin-top:5px;border:3px solid #8F7032;border-radius:5px}
.guarde{position:absolute;right:84px;top:170px;z-index:6;display:flex;align-items:center;gap:12px;background:#231E1A;color:#E9D398;
  font-size:22px;font-weight:700;letter-spacing:2px;text-transform:uppercase;padding:12px 20px;border-radius:6px}
.guarde i{display:inline-block;width:18px;height:24px;background:linear-gradient(135deg,#8E6E2E,#FFF1C7,#B8943F);clip-path:polygon(0 0,100% 0,100% 100%,50% 75%,0 100%)}
.brilho{position:absolute;z-index:15;width:26px;height:26px}
.brilho::before{content:'';position:absolute;inset:0;background:#FFF6DA;
  clip-path:polygon(50% 0,58% 42%,100% 50%,58% 58%,50% 100%,42% 58%,0 50%,42% 42%);
  filter:drop-shadow(0 0 6px #FFE7A8) drop-shadow(0 0 14px #E9C878)}
.btn{display:inline-block;font-size:26px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:#231E1A;padding:18px 30px;border-radius:6px;
  background:linear-gradient(100deg,#B8943F,#F4E2AE 40%,#D9BC74 70%,#B8943F);box-shadow:0 10px 26px rgba(35,30,26,.25)}
"""

FONTES = ('<link href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,500;0,600;0,700;0,800;1,500;1,600;1,700'
          '&family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">')

CAB = '<div class="cab"><span>Letícia Barros · Advocacia</span><b>Trabalhista</b></div>'


def rod(n: int) -> str:
    return f'<div class="rod"><span>Arraste pro lado ›</span><span class="pg">0{n} / 06</span></div>'


def paginas() -> list[str]:
    capa_foto = uri(AQUI / "fotos" / "8988512.jpg", 640, 1440, foco=(0.42, 0.5))
    p4_foto = uri(AQUI / "fotos" / "32260311.jpg", 1080, 1440, foco=(0.5, 0.6))
    retrato = uri(RETRATO, 1080, 960, foco=(0.5, 0.12))

    capa = f"""
<div class="s papel">
  <img src="{capa_foto}" style="position:absolute;right:0;top:0;width:640px;height:1440px;object-fit:cover;z-index:1;
    filter:saturate(.92) contrast(1.03);-webkit-mask-image:linear-gradient(90deg,transparent 0%,#000 30%);">
  <div style="position:absolute;left:0;right:0;bottom:0;height:760px;z-index:2;background:linear-gradient(180deg,rgba(244,238,227,0),rgba(244,238,227,.96) 30%,#F4EEE3 45%)"></div>
  <div style="position:absolute;inset:46px;border:1.5px solid rgba(143,112,50,.45);border-radius:6px;z-index:12"></div>
  {CAB}
  <div class="bloco" style="top:250px;width:620px;right:auto">
    <div style="font-size:24px;font-weight:800;letter-spacing:4px;text-transform:uppercase;color:#8F7032;line-height:1.4">Greve de ônibus<br>na Grande Vitória</div>
    <div class="fio" style="margin:26px 0 30px"></div>
    <div class="g" style="font-size:98px;font-weight:700;line-height:.98;color:#231E1A">Não teve ônibus.<br>Nem Uber.</div>
  </div>
  <div class="bloco" style="bottom:200px">
    <div class="g ouro" style="display:inline-block;font-size:110px;font-style:italic;font-weight:700;line-height:1.0;padding-right:10px">Pode descontar<br>o meu dia?</div>
    <div style="font-size:34px;line-height:1.45;color:#3D2B1F;margin-top:26px;max-width:880px">A pergunta que mais recebi hoje, com a <b>greve do Transcol</b>. A resposta tem regra e tem saída.</div>
  </div>
  <div class="brilho" style="left:700px;bottom:500px"></div><div class="brilho" style="left:660px;bottom:560px;transform:scale(.6)"></div>
  {rod(1)}
</div>"""

    p2 = f"""
<div class="s papel">
  {CAB}
  <div class="fantasma" style="right:-10px;top:170px;font-size:600px">01</div>
  <div class="bloco" style="top:410px">
    <div class="num">01</div>
    <div class="tit">A regra da CLT é <em class="ouro">dura</em></div>
    <div class="txt">Greve de ônibus não está na lista de faltas justificadas da lei. Por isso, <em>em regra, a empresa pode descontar o dia</em>.</div>
    <div class="txt" style="margin-top:24px">E a falta sem justificativa ainda pode levar junto <em>o descanso remunerado da semana</em>.</div>
    <div class="selos"><span class="selo">CLT, art. 473</span><span class="selo">Lei 605/1949, art. 6º</span></div>
  </div>
  {rod(2)}
</div>"""

    p3 = f"""
<div class="s cafe">
  {CAB}
  <img src="{logo()}" style="position:absolute;right:-300px;top:420px;width:980px;opacity:.07;z-index:1">
  <div class="bloco" style="top:410px">
    <div class="num">02</div>
    <div class="tit">E o Uber, <em class="ouro">quem paga?</em></div>
    <div class="txt">A lei não obriga a empresa a pagar Uber ou táxi. O vale-transporte cobre o transporte coletivo.</div>
    <div class="txt" style="margin-top:24px">Mas, se <em>o ônibus era o seu único jeito de chegar</em> e você tentou, o desconto pode ser questionado como força maior.</div>
    <div class="selos"><span class="selo">CLT, art. 501</span><span class="selo">Lei 7.418/1985</span></div>
  </div>
  {rod(3)}
</div>"""

    p4 = f"""
<div class="s" style="background:#231E1A">
  <img src="{p4_foto}" style="position:absolute;inset:0;width:1080px;height:1440px;object-fit:cover;z-index:1;filter:sepia(.12) saturate(.9) contrast(1.02)">
  <div style="position:absolute;inset:0;z-index:2;background:linear-gradient(180deg,rgba(35,30,26,.45),rgba(35,30,26,.15) 40%,rgba(35,30,26,.55))"></div>
  <div class="cab" style="color:#FAF6F0"><span>Letícia Barros · Advocacia</span><b style="color:#E9D398">Trabalhista</b></div>
  <div class="papel" style="position:absolute;left:96px;top:300px;width:820px;padding:56px 60px 60px;z-index:5;border-radius:4px;
     transform:rotate(-2.5deg);box-shadow:0 30px 60px rgba(0,0,0,.35);background:#F4EEE3">
    <div class="num">03</div>
    <div class="g" style="font-size:72px;font-weight:700;line-height:1.02;color:#231E1A;margin-top:10px">O que pode <em class="ouro" style="font-style:italic">evitar</em> o desconto</div>
    <div class="lista">
      <div><i></i><span>A <b>convenção coletiva</b> da sua categoria, que às vezes garante o abono.</span></div>
      <div><i></i><span><b>Trabalhar de casa</b>, se a sua função permitir.</span></div>
      <div><i></i><span><b>Compensar as horas</b> em outro dia, combinado com a empresa.</span></div>
    </div>
  </div>
  <div class="rod" style="color:#FAF6F0"><span>Arraste pro lado ›</span><span class="pg">04 / 06</span></div>
</div>"""

    p5 = f"""
<div class="s papel">
  {CAB}
  <div class="guarde"><i></i>Salve para conferir</div>
  <div class="fantasma" style="right:-10px;top:300px;font-size:600px">04</div>
  <div class="bloco" style="top:410px">
    <div class="num">04</div>
    <div class="tit">Guarde as <em class="ouro">provas</em> de hoje</div>
    <div class="txt">Se o desconto vier, é com elas que você mostra que tentou chegar:</div>
    <div class="check" style="margin-top:20px">
      <div><span></span>Print do app ou foto do ponto sem ônibus</div>
      <div><span></span>Notícia da greve com a data</div>
      <div><span></span>Mensagem avisando a empresa cedo</div>
    </div>
  </div>
  {rod(5)}
</div>"""

    p6 = f"""
<div class="s papel">
  <img src="{retrato}" style="position:absolute;left:0;top:0;width:1080px;height:960px;object-fit:cover;z-index:1;
     -webkit-mask-image:linear-gradient(180deg,#000 70%,transparent 100%)">
  <div style="position:absolute;left:0;right:0;top:0;height:260px;z-index:2;background:linear-gradient(180deg,rgba(35,30,26,.55),rgba(35,30,26,0))"></div>
  <div class="cab" style="color:#FAF6F0"><span>Letícia Barros · Advocacia</span><b style="color:#E9D398">Trabalhista</b></div>
  <div class="bloco" style="top:840px">
    <div class="fio" style="margin-bottom:26px"></div>
    <div class="g" style="font-size:76px;font-weight:700;line-height:1.0;color:#231E1A">Avisar e provar <em class="ouro" style="font-style:italic">protege você.</em></div>
    <div style="font-size:33px;line-height:1.45;color:#3D2B1F;margin-top:22px">Cada categoria tem a sua convenção. <b>Salve este post</b> e mande para quem ficou no ponto hoje.</div>
    <div style="margin-top:30px"><span class="btn">Procure uma advogada</span></div>
  </div>
  <div class="rod"><span>@adv.leticiabarros2</span><span class="pg">OAB/ES 39.948</span></div>
</div>"""
    return [capa, p2, p3, p4, p5, p6]


async def main() -> None:
    saida = AQUI / "paginas"
    saida.mkdir(exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
        for i, corpo in enumerate(paginas(), 1):
            html = f'<!doctype html><html><head><meta charset="utf-8">{FONTES}<style>{CSS}</style></head><body>{corpo}</body></html>'
            await page.set_content(html, wait_until="networkidle")
            await page.evaluate("document.fonts.ready")
            png = Image.open(io.BytesIO(await page.screenshot(type="png"))).convert("RGB").resize((W, H), Image.LANCZOS)
            destino = saida / f"greve-transcol-{i}.png"
            png.save(destino)
            render_criativo._aplicar_acabamento_dourado(str(destino))
            Image.open(destino).convert("RGB").save(destino.with_suffix(".jpg"), "JPEG", quality=93, optimize=True)
            destino.unlink()
            print("ok", destino.with_suffix(".jpg").name)
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
