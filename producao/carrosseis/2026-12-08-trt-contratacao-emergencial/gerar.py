"""Carrossel "fato do dia" (formato B, faixa "Agora"): TRT-ES libera contratação emergencial na greve do Transcol.

Pauta: post da A Gazeta de 08/12/2026 (instagram.com/p/DgsFr6_hmEu). Decisão da relatora, desembargadora Daniele
Corrêa Santa Catarina (TRT-17), a pedido do GVBus. Primeira peça no formato B aprovado em conversa com a Jessica.
Reaproveita CSS, fontes e funções do carrossel da greve de 07/12.

Uso (de apps/api): python ../../producao/carrosseis/2026-12-08-trt-contratacao-emergencial/gerar.py
"""
import asyncio
import importlib.util
import io
from pathlib import Path

from PIL import Image

AQUI = Path(__file__).resolve().parent
ONTEM = AQUI.parent / "2026-12-07-greve-transcol"
_spec = importlib.util.spec_from_file_location("greve_ontem", ONTEM / "gerar.py")
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)  # traz CSS, FONTES, uri(), logo(), render_criativo, playwright

W, H = base.W, base.H
TOTAL = 5

CSS = base.CSS + """
.faixa{position:absolute;left:0;right:0;z-index:8;display:flex;align-items:center;gap:22px;padding:24px 84px;
  background:linear-gradient(100deg,#B8943F,#F4E2AE 40%,#D9BC74 70%,#B8943F);
  font-size:30px;font-weight:800;letter-spacing:5px;text-transform:uppercase;color:#231E1A}
.faixa .pulso{width:24px;height:24px;border-radius:50%;background:#8E2B1F;box-shadow:0 0 0 9px rgba(142,43,31,.22)}
.faixa .data{margin-left:auto;font-weight:700;letter-spacing:2px}
.fonte{position:absolute;z-index:9;font-size:20px;font-weight:600;letter-spacing:1px;color:rgba(250,246,240,.85)}
.chapeu{font-size:24px;font-weight:800;letter-spacing:4px;text-transform:uppercase;color:#8F7032}
.cafe .chapeu{color:#E9D398}
"""

CAB = base.CAB


def rod(n: int) -> str:
    return f'<div class="rod"><span>Arraste pro lado ›</span><span class="pg">0{n} / 0{TOTAL}</span></div>'


def paginas() -> list[str]:
    # Foto 34373687 recortada abaixo da placa do ponto (sem marca de terceiros).
    capa_foto = base.uri(AQUI / "fotos" / "34373687-sem-placa.jpg", 1080, 880, foco=(0.5, 0.3))
    retrato = base.uri(base.RETRATO, 1080, 960, foco=(0.5, 0.12))

    capa = f"""
<div class="s cafe">
  <img src="{capa_foto}" style="position:absolute;left:0;top:0;width:1080px;height:880px;object-fit:cover;z-index:1;
    filter:sepia(.10) saturate(.9) contrast(1.04)">
  <div style="position:absolute;left:0;right:0;top:0;height:300px;z-index:2;background:linear-gradient(180deg,rgba(35,30,26,.6),rgba(35,30,26,0))"></div>
  <div style="position:absolute;left:0;right:0;top:600px;height:280px;z-index:2;background:linear-gradient(180deg,rgba(35,30,26,0),rgba(35,30,26,.55))"></div>
  <div class="cab"><span>Letícia Barros · Advocacia</span><b>Trabalhista</b></div>
  <div class="faixa" style="top:880px"><span class="pulso"></span>Agora · Greve do Transcol<span class="data">08/12</span></div>
  <div class="bloco" style="top:1000px">
    <div class="g" style="font-size:86px;font-weight:700;line-height:1.0;color:#FAF6F0">Justiça libera <em class="ouro" style="font-style:italic">contratar motoristas</em> para os ônibus rodarem</div>
  </div>
  <div class="rod"><span style="color:#E9D398">O que isso muda para você ›</span><span class="pg">01 / 0{TOTAL}</span></div>
</div>"""

    p2 = f"""
<div class="s papel">
  {CAB}
  <div class="fantasma" style="right:-10px;top:170px;font-size:600px">01</div>
  <div class="bloco" style="top:330px">
    <div class="chapeu">TRT-ES · decisão desta terça (8)</div>
    <div class="tit" style="font-size:88px">O que a Justiça <em class="ouro">decidiu hoje</em></div>
    <div class="lista" style="font-size:36px">
      <div><i></i><span>A ordem de sexta, de manter <b>70% da frota no pico</b> e 60% no resto do dia, <b>não foi cumprida</b>.</span></div>
      <div><i></i><span>Por isso, a relatora <em style="font-style:normal;font-weight:700;background:linear-gradient(transparent 60%,rgba(201,169,98,.5) 60%)">autorizou a contratação emergencial e temporária</em> de trabalhadores, a pedido das empresas.</span></div>
      <div><i></i><span>Sem polícia na porta das garagens: quem responde pelo descumprimento é <b>o sindicato e seus diretores</b>.</span></div>
    </div>
  </div>
  {rod(2)}
</div>"""

    p3 = f"""
<div class="s cafe">
  {CAB}
  <img src="{base.logo()}" style="position:absolute;right:-300px;top:420px;width:980px;opacity:.07;z-index:1">
  <div class="bloco" style="top:350px">
    <div class="num">02</div>
    <div class="tit" style="font-size:90px">Pode contratar <em class="ouro">durante a greve?</em></div>
    <div class="txt">Em regra, <em>não</em>. A Lei de Greve proíbe trocar grevistas por substitutos.</div>
    <div class="txt" style="margin-top:24px">A exceção é quando o serviço essencial não é mantido. <em>Ônibus é serviço essencial</em>, e o sindicato tem de garantir o mínimo para a população.</div>
    <div class="selos"><span class="selo">Lei 7.783/89, art. 7º</span><span class="selo">arts. 9º, 10 e 11</span></div>
  </div>
  {rod(3)}
</div>"""

    p4 = f"""
<div class="s papel">
  {CAB}
  <div class="guarde"><i></i>Salve para conferir</div>
  <div class="fantasma" style="right:-10px;top:300px;font-size:600px">03</div>
  <div class="bloco" style="top:350px">
    <div class="num">03</div>
    <div class="tit" style="font-size:90px">E você, que <em class="ouro">ficou no ponto?</em></div>
    <div class="txt">A regra da falta não mudou: greve de ônibus <em>não está na lista de faltas justificadas</em>. Mas o desconto pode ser questionado.</div>
    <div class="check" style="margin-top:22px">
      <div><span></span>Avise a empresa cedo, por escrito</div>
      <div><span></span>Guarde print do app e foto do ponto</div>
      <div><span></span>Peça para trabalhar de casa ou compensar</div>
    </div>
  </div>
  {rod(4)}
</div>"""

    p5 = f"""
<div class="s papel">
  <img src="{retrato}" style="position:absolute;left:0;top:0;width:1080px;height:960px;object-fit:cover;z-index:1;
     -webkit-mask-image:linear-gradient(180deg,#000 70%,transparent 100%)">
  <div style="position:absolute;left:0;right:0;top:0;height:260px;z-index:2;background:linear-gradient(180deg,rgba(35,30,26,.55),rgba(35,30,26,0))"></div>
  <div class="cab" style="color:#FAF6F0"><span>Letícia Barros · Advocacia</span><b style="color:#E9D398">Trabalhista</b></div>
  <div class="bloco" style="top:840px">
    <div class="fio" style="margin-bottom:26px"></div>
    <div class="g" style="font-size:72px;font-weight:700;line-height:1.0;color:#231E1A">A decisão é provisória. <em class="ouro" style="font-style:italic">Pode mudar.</em></div>
    <div style="font-size:33px;line-height:1.45;color:#3D2B1F;margin-top:22px">Sigo acompanhando a greve. <b>Salve este post</b> e mande para quem depende do Transcol.</div>
    <div style="margin-top:30px"><span class="btn">Procure uma advogada</span></div>
  </div>
  <div class="rod"><span>@adv.leticiabarros2</span><span class="pg">OAB/ES 39.948</span></div>
</div>"""
    return [capa, p2, p3, p4, p5]


async def main() -> None:
    saida = AQUI / "paginas"
    saida.mkdir(exist_ok=True)
    async with base.async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
        for i, corpo in enumerate(paginas(), 1):
            html = f'<!doctype html><html><head><meta charset="utf-8">{base.FONTES}<style>{CSS}</style></head><body>{corpo}</body></html>'
            await page.set_content(html, wait_until="networkidle")
            await page.evaluate("document.fonts.ready")
            png = Image.open(io.BytesIO(await page.screenshot(type="png"))).convert("RGB").resize((W, H), Image.LANCZOS)
            destino = saida / f"trt-contratacao-{i}.png"
            png.save(destino)
            base.render_criativo._aplicar_acabamento_dourado(str(destino))
            Image.open(destino).convert("RGB").save(destino.with_suffix(".jpg"), "JPEG", quality=93, optimize=True)
            destino.unlink()
            print("ok", destino.with_suffix(".jpg").name)
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
