"""Peças-modelo da renovação 2027 (paleta Champagne, gelo e ouro + texturas). Pedido da Jessica em 21/12/2026:
"Crie 1 carrossel, 1 estático, com as cores que mandou e as texturas, quero ver exatamente como vai ficar".
Modelos para aprovação: nada aqui é agendado. Versão nova = arquivo novo (material pronto nunca é sobrescrito).

Uso: python gerar.py  →  pecas/*.jpg (1080×1440)"""
from pathlib import Path

from playwright.sync_api import sync_playwright

AQUI = Path(__file__).parent
SAIDA = AQUI / "pecas"
PROD = AQUI.parents[2] / "apps" / "api" / "_saida_producao_1510"
FOTO = lambda n: (PROD / "_fotos_pexels" / n).as_uri()
RETRATO = lambda n: (PROD / "_retratos" / n).as_uri()
VERSAO = "v2"  # v2 (21/12/2026): textura real fotografada, café no lugar do azul, citação nas páginas internas
TEX = lambda n: (AQUI / "texturas" / n).as_uri()  # papel e linho reais (Pexels 7598536, 7794364), tratados

FONTES = ("https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500"
          "&family=Playfair+Display:ital,wght@0,500;0,600;1,500&family=Libre+Franklin:wght@400;500;600;700&display=block")

GRAO = ("url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='f'>"
        "<feTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='3' stitchTiles='stitch'/><feColorMatrix "
        "values='0 0 0 0 .35 0 0 0 0 .3 0 0 0 0 .24 0 0 0 .55 0'/></filter><rect width='100%' height='100%' "
        "filter='url(%23f)'/></svg>\")")

CSS = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1080px;height:1440px;overflow:hidden}}
body{{position:relative;font-family:'Libre Franklin',sans-serif;color:#2E2520;-webkit-font-smoothing:antialiased}}
.abs{{position:absolute}}
.real{{position:absolute;inset:0;pointer-events:none;z-index:2;mix-blend-mode:multiply;background:url('{TEX("papel.jpg")}') center/cover}}
.citacao{{position:absolute;left:72px;right:120px;border-left:4px solid #B8923F;padding:6px 0 6px 30px;font:italic 400 46px/1.25 'EB Garamond';color:#2E2520;z-index:10}}
.citacao b{{display:block;font:600 22px/1 'Libre Franklin';font-style:normal;letter-spacing:.16em;text-transform:uppercase;color:#8C6B2C;margin-bottom:14px}}
.grao{{position:absolute;inset:0;pointer-events:none;mix-blend-mode:multiply;opacity:.14;background-image:{GRAO};z-index:50}}
.fib{{position:absolute;inset:0;pointer-events:none;z-index:1;opacity:.5;background-image:repeating-linear-gradient(97deg,rgba(120,95,55,.07) 0 1px,transparent 1px 7px),repeating-linear-gradient(4deg,rgba(120,95,55,.05) 0 1px,transparent 1px 15px)}}
.verge{{position:absolute;inset:0;z-index:1;background-image:repeating-linear-gradient(0deg,rgba(120,95,55,.085) 0 1px,transparent 1px 6px),repeating-linear-gradient(90deg,transparent 0 246px,rgba(120,95,55,.11) 246px 250px)}}
.cetim{{position:absolute;inset:0;z-index:1;background:linear-gradient(118deg,transparent 8%,rgba(255,255,255,.5) 22%,transparent 36%,transparent 50%,rgba(255,250,235,.4) 62%,transparent 76%),linear-gradient(118deg,rgba(140,107,44,.08),transparent 45%,rgba(140,107,44,.1) 95%)}}
.perola{{position:absolute;inset:0;z-index:1;background:radial-gradient(60% 45% at 12% 12%,rgba(233,218,189,.9),transparent 70%),radial-gradient(55% 40% at 92% 30%,rgba(213,222,231,.8),transparent 70%),radial-gradient(70% 50% at 25% 92%,rgba(235,213,200,.85),transparent 70%)}}
.faixa{{position:absolute;left:0;right:0;height:16px;z-index:60;background:linear-gradient(90deg,#8C6B2C,#E9D39A 28%,#B8923F 52%,#F2E2B0 74%,#9A7733)}}
.faixa.t{{top:0}}.faixa.b{{bottom:0}}
.ouro{{background:linear-gradient(100deg,#7E5F25,#C9A962 28%,#F4E6B8 46%,#B8923F 64%,#8C6B2C);-webkit-background-clip:text;background-clip:text;color:transparent}}
.topo{{position:absolute;left:72px;right:72px;top:62px;display:flex;justify-content:space-between;font:600 24px/1 'Libre Franklin';letter-spacing:.16em;text-transform:uppercase;color:#8C6B2C;z-index:10}}
.rodape{{position:absolute;left:72px;right:72px;bottom:52px;display:flex;justify-content:space-between;align-items:center;font:600 22px/1 'Libre Franklin';letter-spacing:.14em;text-transform:uppercase;z-index:10}}
.foto{{position:absolute;object-fit:cover;border:14px solid #FBFAF7;box-shadow:0 0 0 2px #C9A962,0 30px 50px -28px rgba(60,40,20,.55);z-index:5}}
.mk{{background:linear-gradient(transparent 58%,#EADBB9 58%,#EADBB9 94%,transparent 94%);padding:0 .06em}}
.ouro-esc{{background:linear-gradient(100deg,#5E4718,#8C6B2C 30%,#C9A962 50%,#8C6B2C 70%,#6E521C);-webkit-background-clip:text;background-clip:text;color:transparent}}
.fio{{position:absolute;height:3px;background:linear-gradient(90deg,#8C6B2C,#F2E2B0 50%,#9A7733);z-index:10}}
"""


def pagina(fundo, textura, miolo):
    return (f"<!doctype html><html lang=pt-BR><head><meta charset=utf-8><link rel=stylesheet href='{FONTES}'>"
            f"<style>{CSS}</style></head><body style='background:{fundo}'>"
            f"{'' if textura == 'fib' else f'<div class={textura}></div>'}<div class=real></div>{miolo}<div class=grao></div>"
            "<div class='faixa t'></div><div class='faixa b'></div></body></html>")


# ---------- estático: Manchete (layout 05 adaptado), papel vergê ----------
ESTATICO = pagina("#F4ECDC", "verge", f"""
<div class=topo><span>Letícia Barros</span><span>Direito do trabalho</span></div>
<div class=abs style="left:72px;top:150px;width:900px;font:500 118px/1.0 'Playfair Display';letter-spacing:-.01em;z-index:10">Saiu às 23h.<br>Voltou às 7h.</div>
<div class=abs style="left:56px;top:418px;padding:14px 26px 18px;background:linear-gradient(100deg,#B8923F,#E9D39A 30%,#F4E6B8 50%,#C9A962 75%,#A8873E);box-shadow:0 10px 24px -14px rgba(60,40,20,.6);transform:rotate(-1.2deg);z-index:11">
  <span style="font:italic 500 60px/1 'Playfair Display';color:#2E2520">Faltaram 3 horas de descanso.</span></div>
<img class=foto src="{FOTO('7623555.jpg')}" style="left:430px;top:600px;width:578px;height:640px;object-position:50% 62%;transform:rotate(1.4deg)">
<div class=abs style="left:72px;top:640px;width:318px;font:400 33px/1.38 'Libre Franklin';z-index:10">A CLT garante <b style="font-weight:700">11 horas seguidas</b> de descanso entre uma jornada e outra.</div>
<div class=fio style="left:72px;top:930px;width:120px"></div>
<div class=abs style="left:72px;top:956px;width:318px;font:italic 400 40px/1.2 'Playfair Display';color:#2E2520;z-index:10">Hora que falta vira hora extra.</div>
<div class=abs style="left:72px;top:1130px;font:600 24px/1 'Libre Franklin';letter-spacing:.12em;color:#8C6B2C;z-index:10">ART. 66 DA CLT</div>
<div class=rodape><span style="color:#2E2520">OAB/ES 39.948</span><span style="background:#2E2520;padding:14px 22px;border-radius:2px"><span class=ouro>Leia a legenda →</span></span></div>
""")

# ---------- carrossel: 7 páginas ----------
DIREITOS = [
    ("Estabilidade no emprego",
     "Da confirmação da gravidez até 5 meses depois do parto, a empresa não pode demitir sem justa causa. "
     "<span class=mk>Vale mesmo se ninguém sabia</span> da gravidez na hora da demissão.",
     "ADCT, art. 10, II, “b” · Súmula 244, I e II, do TST", "#F6F5F1", "fib",
     "Demitida grávida sem justa causa? Cabe voltar ao emprego ou receber a indenização do período."),
    ("Consultas e exames",
     "Você pode sair do trabalho para <span class=mk>pelo menos 6 consultas</span> e exames do pré-natal, "
     "sem desconto no salário.",
     "CLT, art. 392, § 4º, II", "#E9DABD", "cetim",
     "Peça a declaração de comparecimento em cada consulta e guarde todas."),
    ("Mudar de função",
     "Se a saúde pedir, você pode trocar de função durante a gravidez e <span class=mk>voltar para a antiga</span> "
     "quando retornar ao trabalho.",
     "CLT, art. 392, § 4º, I", "#F6F5F1", "fib",
     "Faça o pedido por escrito, com o atestado do médico anexado."),
    ("Licença-maternidade",
     "<span class=mk>120 dias</span> de licença, sem perder o emprego nem o salário. Na empresa que faz parte do "
     "programa Empresa Cidadã, podem ser 180.",
     "CF, art. 7º, XVIII · CLT, art. 392, § 1º · Lei 11.770/2008", "#E9DABD", "cetim",
     "A licença pode começar até 28 dias antes do parto, com atestado médico."),
    ("Pausas para amamentar",
     "Até o bebê completar 6 meses, são <span class=mk>dois descansos de meia hora</span> por dia para amamentar, "
     "além dos intervalos normais.",
     "CLT, art. 396, § 2º", "#F6F5F1", "fib",
     "Os horários das pausas são combinados entre você e a empresa."),
]


def pg_direito(i, titulo, texto, base, fundo, textura, pratica):
    n = i + 2
    return pagina(fundo, textura, f"""
<div class=topo><span>Gestante no trabalho</span><span>{n:02d}/07</span></div>
<div class='abs ouro-esc' style="left:58px;top:120px;font:500 300px/1 'EB Garamond';letter-spacing:-.02em;z-index:10">{i + 1:02d}</div>
<div class=abs style="left:72px;top:470px;width:820px;font:500 92px/1.02 'EB Garamond';z-index:10">{titulo}</div>
<div class=fio style="left:72px;top:{690 if len(titulo) > 17 else 600}px;width:140px"></div>
<div class=abs style="left:72px;top:{730 if len(titulo) > 17 else 640}px;width:800px;font:400 40px/1.42 'Libre Franklin';z-index:10">{texto}</div>
<div class=citacao style="top:1040px"><b>Na prática</b>{pratica}</div>
<div class=rodape><span style="color:#8C6B2C;letter-spacing:.08em;text-transform:none;font-weight:600;font-size:24px">{base}</span><span style="color:#2E2520">→</span></div>
""")


CAPA = pagina("#F6F5F1", "fib", f"""
<img src="{FOTO('6991886.jpg')}" class=abs style="left:0;top:0;width:1080px;height:830px;object-fit:cover;object-position:50% 40%;z-index:2">
<div class=abs style="left:72px;top:62px;z-index:8;background:rgba(246,245,241,.92);padding:12px 18px;font:600 24px/1 'Libre Franklin';letter-spacing:.16em;color:#2E2520">LETÍCIA BARROS · 01/07</div>
<div class=abs style="left:0;right:0;top:830px;bottom:0;background:#2E2520;z-index:3"></div>
<div class=abs style="left:0;right:0;top:826px;height:8px;z-index:4;background:linear-gradient(90deg,#8C6B2C,#E9D39A 28%,#B8923F 52%,#F2E2B0 74%,#9A7733)"></div>
<div class=abs style="left:72px;top:880px;width:940px;z-index:10">
  <div class=ouro style="font:600 150px/.95 'EB Garamond';display:inline-block">5 direitos</div>
  <div style="font:500 70px/1.05 'EB Garamond';color:#F6F5F1;margin-top:10px">de quem está grávida e trabalha</div>
  <div style="font:italic 400 48px/1.2 'EB Garamond';color:#E9DABD;margin-top:22px">e que a empresa não pode negar.</div>
</div>
<div class=abs style="right:72px;bottom:56px;z-index:10;font:600 22px/1 'Libre Franklin';letter-spacing:.16em;color:#E9DABD">ARRASTE →</div>
""")

FECHO = pagina("#F5F2EE", "perola", f"""
<div class=topo><span>Letícia Barros</span><span>07/07</span></div>
<div class=abs style="left:430px;right:-40px;top:300px;bottom:0;border-radius:400px 400px 0 0;background:#E9DABD;box-shadow:inset 0 0 0 5px #C9A962;z-index:2"></div>
<img src="{RETRATO('estudio-claro-cadeira.jpg')}" class=abs style="left:470px;top:330px;width:560px;height:1110px;object-fit:cover;object-position:50% 20%;border-radius:380px 380px 0 0;z-index:3">
<div class=abs style="left:72px;top:150px;width:520px;font:500 84px/1.02 'EB Garamond';z-index:10">Salve antes de <i style="color:#8C6B2C">contar no trabalho.</i></div>
<div class=fio style="left:72px;top:560px;width:140px"></div>
<div class=abs style="left:72px;top:600px;width:340px;font:400 34px/1.42 'Libre Franklin';z-index:10">E mande para quem está esperando um bebê.</div>
<div class=abs style="left:72px;top:1180px;width:340px;z-index:10">
  <div style="font:600 46px/1.1 'EB Garamond'">Letícia Barros</div>
  <div style="font:500 24px/1.5 'Libre Franklin';letter-spacing:.1em;color:#6B5848;margin-top:8px">ADVOGADA<br>OAB/ES 39.948</div>
</div>
""")


def render(html, nome, pg):
    arq = SAIDA / f"{nome}.html"
    arq.write_text(html, encoding="utf-8")
    pg.goto(arq.as_uri())
    pg.evaluate("document.fonts.ready")
    pg.wait_for_timeout(600)
    png = SAIDA / f"{nome}.png"
    pg.screenshot(path=str(png))
    from PIL import Image
    Image.open(png).convert("RGB").save(SAIDA / f"{nome}.jpg", quality=93)
    png.unlink()
    arq.unlink()


def main():
    SAIDA.mkdir(exist_ok=True)
    paginas = [("estatico-manchete-interjornada", ESTATICO), ("carrossel-gestante-1", CAPA)]
    paginas += [(f"carrossel-gestante-{i + 2}", pg_direito(i, *d)) for i, d in enumerate(DIREITOS)]
    paginas += [("carrossel-gestante-7", FECHO)]
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1440})
        for nome, html in paginas:
            alvo = SAIDA / f"{nome}-{VERSAO}.jpg"
            if alvo.exists():
                raise SystemExit(f"{alvo.name} já existe: suba VERSAO para não sobrescrever")
            render(html, f"{nome}-{VERSAO}", pg)
            print("ok", alvo.name)
        b.close()


if __name__ == "__main__":
    main()
