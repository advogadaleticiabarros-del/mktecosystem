"""Uma arte de cada estilo da marca na paleta 2027 (Champagne, gelo e ouro; acento escuro em café/espresso).
Pedido da Jessica em 21/12/2026: "preciso que crie uma arte com cada um dos meus estilos, quero ver como cada um ficará
de fato". A estrutura de cada estilo segue o documento dele em docs/ESTILO_*.md e nas skills; mudam cor e textura.
Modelos para aprovação: nada é agendado. Versão nova = arquivo novo.

Uso: python gerar_estilos.py  →  pecas/estilo-*.jpg"""
from pathlib import Path

from playwright.sync_api import sync_playwright

AQUI = Path(__file__).parent
SAIDA = AQUI / "pecas"
RAIZ = AQUI.parents[2]
PROD = RAIZ / "apps" / "api" / "_saida_producao_1510"
SITE = Path("C:/Users/prosy/Desktop/PROJETOS/modelo-visual-site/assets")
FOTO = lambda n: (PROD / "_fotos_pexels" / n).as_uri()
RETRATO = lambda n: (PROD / "_retratos" / n).as_uri()
RECORTE = lambda n: (RAIZ / "producao/estilos/papel-e-ouro/motion-diario/mito-lei/_recortes" / n).as_uri()
VERSAO = "v2"  # v2 (21/12/2026): papel, linho e sombra de janela reais (fotos Pexels tratadas) no lugar do ruído gerado
TEX = lambda n: (AQUI / "texturas" / n).as_uri()

CAFE = "#2E2520"
OURO_ESC = "#8C6B2C"
FONTES = ("https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500"
          "&family=Playfair+Display:ital,wght@0,500;0,600;1,500&family=Libre+Franklin:wght@400;500;600;700&display=block")
GRAO = ("url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='f'>"
        "<feTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='3' stitchTiles='stitch'/><feColorMatrix "
        "values='0 0 0 0 .35 0 0 0 0 .3 0 0 0 0 .24 0 0 0 .55 0'/></filter><rect width='100%' height='100%' "
        "filter='url(%23f)'/></svg>\")")
FAIXA = "linear-gradient(90deg,#8C6B2C,#E9D39A 28%,#B8923F 52%,#F2E2B0 74%,#9A7733)"

CSS = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
body{{position:relative;overflow:hidden;font-family:'Libre Franklin',sans-serif;color:{CAFE};-webkit-font-smoothing:antialiased}}
.a{{position:absolute}}
.real{{position:absolute;inset:0;pointer-events:none;z-index:2;mix-blend-mode:multiply;background:url('{TEX("papel.jpg")}') center/cover}}
.real-linho{{position:absolute;inset:0;pointer-events:none;z-index:2;mix-blend-mode:multiply;background:url('{TEX("linho.jpg")}') center/cover}}
.janela{{position:absolute;inset:0;pointer-events:none;z-index:3;mix-blend-mode:multiply;opacity:.55;background:url('{TEX("janela.jpg")}') center/cover}}
.grao{{position:absolute;inset:0;pointer-events:none;mix-blend-mode:multiply;opacity:.14;background-image:{GRAO};z-index:50}}
.fib{{position:absolute;inset:0;pointer-events:none;z-index:1;opacity:.5;background-image:repeating-linear-gradient(97deg,rgba(120,95,55,.07) 0 1px,transparent 1px 7px),repeating-linear-gradient(4deg,rgba(120,95,55,.05) 0 1px,transparent 1px 15px)}}
.verge{{position:absolute;inset:0;z-index:1;background-image:repeating-linear-gradient(0deg,rgba(120,95,55,.085) 0 1px,transparent 1px 6px),repeating-linear-gradient(90deg,transparent 0 246px,rgba(120,95,55,.11) 246px 250px)}}
.linho{{position:absolute;inset:0;z-index:1;opacity:.9;background-image:repeating-linear-gradient(0deg,rgba(120,95,55,.08) 0 1px,transparent 1px 3px),repeating-linear-gradient(90deg,rgba(120,95,55,.07) 0 1px,transparent 1px 3px)}}
.cetim{{position:absolute;inset:0;z-index:1;background:linear-gradient(118deg,transparent 8%,rgba(255,255,255,.5) 22%,transparent 36%,transparent 50%,rgba(255,250,235,.4) 62%,transparent 76%),linear-gradient(118deg,rgba(140,107,44,.08),transparent 45%,rgba(140,107,44,.1) 95%)}}
.perola{{position:absolute;inset:0;z-index:1;background:radial-gradient(60% 40% at 12% 12%,rgba(233,218,189,.9),transparent 70%),radial-gradient(55% 35% at 92% 30%,rgba(213,222,231,.8),transparent 70%),radial-gradient(70% 45% at 25% 92%,rgba(235,213,200,.85),transparent 70%)}}
.brilho{{position:absolute;inset:0;z-index:2;background:radial-gradient(55% 30% at 100% 0%,rgba(242,226,176,.55),transparent 70%)}}
.faixa{{position:absolute;left:0;right:0;height:16px;z-index:60;background:{FAIXA}}}
.ouro{{background:linear-gradient(100deg,#5E4718,#8C6B2C 30%,#C9A962 50%,#8C6B2C 70%,#6E521C);-webkit-background-clip:text;background-clip:text;color:transparent}}
.ouro-cl{{background:linear-gradient(100deg,#8C6B2C,#C9A962 28%,#F4E6B8 46%,#B8923F 64%,#8C6B2C);-webkit-background-clip:text;background-clip:text;color:transparent}}
.mk{{background:linear-gradient(transparent 58%,#EADBB9 58%,#EADBB9 94%,transparent 94%);padding:0 .06em}}
.fio{{position:absolute;height:3px;background:linear-gradient(90deg,#8C6B2C,#F2E2B0 50%,#9A7733);z-index:10}}
.k{{font:600 24px/1 'Libre Franklin';letter-spacing:.16em;text-transform:uppercase;color:{OURO_ESC}}}
.ser{{font-family:'EB Garamond',serif}}
.ass{{font:600 22px/1 'Libre Franklin';letter-spacing:.14em;text-transform:uppercase}}
"""


def pagina(w, h, fundo, texturas, miolo, faixas=(0, None)):
    topo, base = faixas
    base = h - 16 if base is None else base
    nomes = [t for t in texturas.split() if t not in ("fib", "linho")]
    nomes.append("real-linho" if "linho" in texturas.split() else "real")
    camadas = "".join(f"<div class={t}></div>" for t in nomes)
    return (f"<!doctype html><html lang=pt-BR><head><meta charset=utf-8><link rel=stylesheet href='{FONTES}'>"
            f"<style>{CSS} html,body{{width:{w}px;height:{h}px}}</style></head><body style='background:{fundo}'>"
            f"{camadas}{miolo}<div class=grao></div><div class=faixa style='top:{topo}px'></div>"
            f"<div class=faixa style='top:{base}px'></div></body></html>")


# 1. Flagrante: capa do Reels, variação textura (agora champagne com brilho, sem café de fundo)
FLAGRANTE = pagina(1080, 1920, "#E9DABD", "cetim fib brilho", f"""
<div class='a k' style="left:96px;top:300px;z-index:10">Flagrante · Mensagem fora do horário</div>
<div class='a ser ouro' style="left:84px;top:350px;font-size:300px;line-height:1;font-weight:500;z-index:10">23:47</div>
<div class=a style="left:96px;top:740px;width:700px;background:#FBFAF7;border-radius:34px 34px 34px 8px;padding:30px 36px;box-shadow:0 24px 44px -24px rgba(60,40,20,.5);z-index:10">
  <div style="font:600 24px/1 'Libre Franklin';color:{OURO_ESC};letter-spacing:.06em;margin-bottom:14px">Chefe</div>
  <div style="font:400 44px/1.3 'Libre Franklin'">Viu o que eu mandei? Preciso pra amanhã cedo.</div>
  <div style="font:500 22px/1 'Libre Franklin';color:#6B5848;text-align:right;margin-top:12px">23:47</div>
</div>
<div class='a ser' style="left:96px;top:1150px;width:880px;font:italic 500 104px/1.05 'EB Garamond';z-index:10"><span class=mk>Tem que responder?</span></div>
<div class=fio style="left:96px;top:1500px;width:140px"></div>
<div class='a ass' style="left:96px;right:96px;top:1560px;display:flex;justify-content:space-between;z-index:10"><span>Letícia Barros · OAB/ES 39.948</span><span style="color:{OURO_ESC}">Assista →</span></div>
""", faixas=(240, 1664))

# 2. Moldura Viva: capa do Mito ou Lei (pessoa saindo da moldura)
FX, FY, FW, FH = 150, 640, 780, 600          # moldura
PW = 780; PH = round(PW * 1300 / 867)        # foto 12911213 (867×1300) na largura da moldura
PY = FY - round(PH * .30)                    # topo da moldura corta a foto em 30%: a cabeça sai por cima
MOLDURA = pagina(1080, 1920, "#F4EEE3", "fib brilho", f"""
<div class='a ser' style="left:96px;top:300px;font:italic 500 112px/1 'EB Garamond';z-index:10">Mito ou <span class=ouro>Lei?</span></div>
<div class=a style="left:{FX - 14}px;top:{FY - 14}px;width:{FW + 28}px;height:{FH + 28}px;background:#FBFAF7;box-shadow:0 0 0 3px #C9A962,0 34px 60px -30px rgba(60,40,20,.55);z-index:4"></div>
<div class=a style="left:{FX}px;top:{FY}px;width:{FW}px;height:{FH}px;overflow:hidden;z-index:5">
  <img src="{FOTO('12911213.jpg')}" class=a style="left:0;top:{PY - FY}px;width:{PW}px;height:{PH}px"></div>
<img src="{RECORTE('12911213.png')}" class=a style="left:{FX}px;top:{PY}px;width:{PW}px;height:{PH}px;clip-path:inset(0 0 {PH - (FY - PY) - 6}px 0);z-index:7;filter:drop-shadow(0 6px 8px rgba(60,40,20,.25))">
<div class='a ser' style="left:96px;right:96px;top:1300px;font:italic 400 58px/1.15 'EB Garamond';z-index:10">“Quem pede demissão perde as férias.”</div>
<div class=a style="left:96px;top:1470px;display:flex;gap:18px;font:700 30px/1 'Libre Franklin';letter-spacing:.12em;z-index:10">
  <span style="border:3px solid {CAFE};padding:20px 38px">MITO</span>
  <span style="background:{FAIXA};padding:23px 41px">LEI</span></div>
<div class='a ass' style="left:96px;top:1600px;z-index:10">Letícia Barros · OAB/ES 39.948</div>
""", faixas=(240, 1664))

# 3. Notícia, capa Recorte (sem foto)
NOTICIA = pagina(1080, 1440, "#F2E6D0", "linho", f"""
<div class='a k' style="left:72px;top:62px;z-index:10">Letícia Barros · Notícia</div>
<div class='a k' style="right:72px;top:62px;z-index:10;color:{CAFE}">Lei 14.611/2023</div>
<div class=a style="left:86px;top:140px;width:900px;height:640px;background:#FCFAF4;transform:rotate(-2deg);box-shadow:0 30px 50px -30px rgba(60,40,20,.55);padding:44px 48px;z-index:5">
  <div style="font:600 20px/1 'Libre Franklin';letter-spacing:.18em;color:#6B5848;border-bottom:2px solid {CAFE};padding-bottom:12px">LEI Nº 14.611, DE 3 DE JULHO DE 2023</div>
  <div style="font:600 54px/1.08 'EB Garamond';margin:22px 0 20px">Igualdade salarial entre mulheres e homens</div>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:28px">
    <div style="font:400 26px/1.45 'EB Garamond'">Art. 2º <span class=mk>A igualdade salarial e de critérios remuneratórios entre mulheres e homens</span> para a realização de trabalho de igual valor ou no exercício da mesma função <span class=mk>é obrigatória</span> e será garantida nos termos desta Lei.</div>
    <div>{''.join(f"<div style='height:12px;background:rgba(46,37,32,.13);margin:0 0 16px;width:{w}%'></div>" for w in (100, 94, 98, 88, 100, 91, 97, 60))}</div>
  </div>
</div>
<div class=a style="left:820px;top:690px;width:190px;height:190px;border-radius:50%;background:{FAIXA};display:flex;align-items:center;justify-content:center;text-align:center;font:700 26px/1.1 'Libre Franklin';letter-spacing:.1em;transform:rotate(9deg);box-shadow:0 14px 26px -12px rgba(60,40,20,.6);z-index:8">LEI EM<br>VIGOR</div>
<div class='a ser' style="left:72px;top:900px;width:760px;font:500 92px/1.02 'EB Garamond';z-index:10">Mesma função, <i>mesmo salário.</i></div>
<div class=a style="left:72px;top:1120px;width:720px;font:400 32px/1.4 'Libre Franklin';z-index:10">Empresas com 100 ou mais empregados publicam um relatório de transparência salarial a cada seis meses.</div>
<div class='a ass' style="left:72px;right:72px;bottom:52px;display:flex;justify-content:space-between;z-index:10"><span>OAB/ES 39.948</span><span style="color:{OURO_ESC}">Leia a legenda →</span></div>
""")

# 4. Palavra de Ouro, composição "faixa de cinema" (agora em fundo gelo)
PALAVRA = pagina(1080, 1440, "#F6F5F1", "fib", f"""
<div class='a k' style="left:96px;top:70px;z-index:10">Letícia Barros</div>
<div class='a ser ouro' style="left:90px;top:120px;font-size:212px;line-height:1;font-weight:500;letter-spacing:.01em;z-index:10">SALÁRIO</div>
<div class=fio style="left:0;right:0;top:400px;height:5px"></div>
<img src="{FOTO('8719576.jpg')}" class=a style="left:0;top:405px;width:1080px;height:520px;object-fit:cover;object-position:50% 55%;filter:grayscale(1) sepia(.14) contrast(1.06);z-index:3">
<div class=fio style="left:0;right:0;top:925px;height:5px"></div>
<div class='a ser' style="left:96px;top:990px;width:900px;font:500 84px/1.05 'EB Garamond';z-index:10">tem data: até o <i style="font-weight:400">5º dia útil.</i></div>
<div class=a style="left:96px;top:1200px;width:820px;font:400 30px/1.4 'Libre Franklin';z-index:10">Depois disso, já é atraso. Art. 459, § 1º, da CLT.</div>
<div class='a ass' style="left:96px;bottom:52px;z-index:10">Letícia Barros · OAB/ES 39.948</div>
""")

# 5. Papel e Ouro: peça-objeto (recibo do 13º)
PAPEL = pagina(1080, 1440, "#F6F5F1", "verge", f"""
<div class=a style="left:96px;right:96px;top:70px;display:flex;justify-content:space-between;z-index:10" ><span class=k style="color:{CAFE}">Letícia Barros</span><span class=k>Dezembro</span></div>
<div class=a style="left:96px;right:96px;top:112px;height:9px;border-top:2px solid #B8923F;border-bottom:2px solid #B8923F;z-index:10"></div>
<div class='a ser' style="left:96px;top:170px;width:880px;font:500 104px/1.0 'EB Garamond';letter-spacing:-.015em;z-index:10">Cadê a <i style="font-weight:400">segunda parcela?</i></div>
<div class=a style="left:250px;top:470px;width:700px;background:#FFFFFF;transform:rotate(1.6deg);padding:46px 52px 70px;box-shadow:0 30px 50px -28px rgba(60,40,20,.5);z-index:6;-webkit-mask:linear-gradient(#000 0 0) top/100% calc(100% - 22px) no-repeat,conic-gradient(from -45deg at bottom,#0000,#000 1deg 89deg,#0000 90deg) bottom/44px 22px repeat-x">
  <div style="font:700 24px/1 'Libre Franklin';letter-spacing:.2em;text-align:center;border-bottom:2px dashed #C9BBA3;padding-bottom:22px">RECIBO · 13º SALÁRIO</div>
  <div style="display:flex;justify-content:space-between;font:500 36px/1 'Libre Franklin';margin-top:40px"><span>1ª parcela</span><span style="flex:1;border-bottom:3px dotted #C9BBA3;margin:0 16px 8px"></span><span>até 30/11</span></div>
  <div style="display:flex;justify-content:space-between;font:500 36px/1 'Libre Franklin';margin-top:38px"><span>2ª parcela</span><span style="flex:1;border-bottom:3px dotted #C9BBA3;margin:0 16px 8px"></span><span class=mk>até 20/12</span></div>
  <div style="margin-top:46px;font:italic 400 34px/1.3 'EB Garamond';color:#6B5848">Venceu ontem.</div>
</div>
<div class=a style="left:96px;top:1080px;width:520px;font:400 32px/1.42 'Libre Franklin';z-index:10">Se ainda não caiu, já está em atraso. Guarde o holerite.</div>
<div class=a style="left:96px;top:1240px;font:600 24px/1 'Libre Franklin';letter-spacing:.1em;color:{OURO_ESC};z-index:10">LEI 4.749/1965, ART. 1º</div>
<div class='a ass' style="left:96px;bottom:52px;z-index:10">OAB/ES 39.948</div>
""")

# 6. Verbete: página de dicionário
VERBETE = pagina(1080, 1440, "#F6F5F1", "fib", f"""
<div class=a style="left:96px;right:96px;top:70px;display:flex;justify-content:space-between;align-items:flex-end;z-index:10"><span class=k>Dicionário</span><span class='ser ouro' style="font:500 86px/.8 'EB Garamond'">A</span></div>
<div class=a style="left:96px;right:96px;top:140px;height:9px;border-top:2px solid #B8923F;border-bottom:2px solid #B8923F;z-index:10"></div>
<div class='a ser' style="left:96px;top:190px;font:500 120px/1 'EB Garamond';letter-spacing:-.015em;z-index:10">aviso prévio</div>
<div class='a ser' style="left:96px;top:330px;font:italic 400 42px/1 'EB Garamond';color:#6B5848;z-index:10">a·vi·so pré·vi·o, <span style="color:{OURO_ESC}">s.m.</span></div>
<div class='a ser' style="left:96px;top:420px;width:880px;font:500 70px/1.08 'EB Garamond';z-index:10">1. O tempo de aviso antes do fim do contrato de trabalho.</div>
<div class=a style="left:96px;top:690px;width:500px;font:400 32px/1.45 'Libre Franklin';z-index:10"><b style="font-weight:600">2.</b> São 30 dias, mais 3 por ano trabalhado, até o limite de 90 (Lei 12.506/2011).</div>
<div class='a ser' style="left:96px;top:900px;width:500px;font:italic 400 40px/1.3 'EB Garamond';z-index:10">Ex.: quando a empresa dispensa, a jornada cai 2 horas por dia ou são 7 dias corridos de folga (art. 488 da CLT).</div>
<img src="{FOTO('6892909.jpg')}" class=a style="left:640px;top:690px;width:344px;height:440px;object-fit:cover;object-position:50% 40%;border:10px solid #FBFAF7;box-shadow:0 0 0 2px #C9A962,0 24px 40px -24px rgba(60,40,20,.5);z-index:6">
<div class=a style="left:640px;top:1150px;width:344px;font:500 24px/1.3 'Libre Franklin';color:#6B5848;z-index:10"><b style="font-weight:600;color:{CAFE}">Fig. 1.</b> A contagem dos dias.</div>
<div class='a ass' style="left:96px;bottom:52px;z-index:10">Letícia Barros · OAB/ES 39.948</div>
""")

# 7. Frase (card tipográfico)
FRASE = pagina(1080, 1440, "#E9DABD", "cetim janela", f"""
<div class='a ser ouro' style="left:80px;top:60px;font-size:420px;line-height:1;z-index:10">“</div>
<div class=a style="left:96px;top:430px;width:880px;font:500 118px/1.02 'Playfair Display';letter-spacing:-.01em;z-index:10">Atestado não é favor. <i style="color:{OURO_ESC}">É documento.</i></div>
<div class=fio style="left:96px;top:1050px;width:140px"></div>
<div class=a style="left:96px;top:1090px;font:500 28px/1.4 'Libre Franklin';z-index:10">Falta por doença comprovada é justificada.<br><span style="color:#6B5848">Lei 605/1949, art. 6º.</span></div>
<div class='a ass' style="left:96px;right:96px;bottom:52px;display:flex;justify-content:space-between;z-index:10"><span>Letícia Barros</span><span>OAB/ES 39.948</span></div>
""")

# 8. Pergunta ("Me faça uma pergunta")
PERGUNTA = pagina(1080, 1440, "#E9DABD", "cetim fib", f"""
<img src="{(SITE / 'logo/logo-800x800.png').as_uri()}" class=a style="left:-160px;top:300px;width:900px;opacity:.07;transform:rotate(-18deg);z-index:2">
<img src="{(SITE / 'logo/logo-800x800.png').as_uri()}" class=a style="left:72px;top:60px;width:150px;filter:drop-shadow(0 8px 14px rgba(60,40,20,.35));z-index:10">
<div class=a style="left:72px;top:250px;width:640px;background:#FBFAF7;border-radius:30px 30px 30px 6px;padding:38px 42px 44px;box-shadow:0 26px 46px -24px rgba(60,40,20,.5);z-index:9">
  <div style="font:600 24px/1 'Libre Franklin';letter-spacing:.14em;text-transform:uppercase;color:{OURO_ESC};margin-bottom:20px">Me faça uma pergunta:</div>
  <div style="font:500 64px/1.08 'EB Garamond'">Trabalho de domingo a domingo. <i>Isso é permitido?</i></div>
</div>
<img src="{(SITE / 'images/hero-leticia-sem-fundo.png').as_uri()}" class=a style="right:-40px;bottom:120px;height:900px;filter:drop-shadow(0 20px 24px rgba(60,40,20,.35));z-index:7">
<div class=a style="left:0;right:0;bottom:16px;height:120px;background:#FBFAF7;display:flex;align-items:center;gap:20px;padding:0 72px;z-index:12">
  <img src="{RETRATO('real-perfil.jpg')}" style="width:76px;height:76px;border-radius:50%;object-fit:cover;object-position:50% 25%;box-shadow:0 0 0 3px #C9A962">
  <div><div style="font:600 30px/1.2 'Libre Franklin'">@adv.leticiabarros2 <span style="display:inline-block;width:28px;height:28px;border-radius:50%;background:{FAIXA};color:{CAFE};font-size:18px;line-height:28px;text-align:center;vertical-align:3px">✓</span></div>
  <div style="font:500 24px/1.3 'Libre Franklin';color:#6B5848">Direito do Trabalho · OAB/ES 39.948</div></div>
</div>
""")

# 9. Domingo com a Dra.: capa do Reels, retrato real sentada em quadro 3D
DOMINGO = pagina(1080, 1920, "#F5F2EE", "perola janela", f"""
<div class='a k' style="left:96px;top:300px;z-index:10">Domingo com a Dra. · 15h30</div>
<div class='a ser' style="left:96px;top:350px;width:880px;font:500 96px/1.02 'EB Garamond';z-index:10">O que eu mais ouço <i>no escritório</i></div>
<div class=a style="left:180px;top:640px;width:720px;height:880px;perspective:1600px;z-index:4">
  <div style="position:absolute;inset:0;transform:rotateY(-14deg);transform-origin:left center;background:linear-gradient(160deg,#F0E4CC,#E3CFAE);box-shadow:inset 0 0 0 22px #B8923F,inset 0 0 0 24px #F2E2B0,inset 0 0 0 30px #8C6B2C,30px 40px 60px -30px rgba(60,40,20,.6)"></div></div>
<img src="{(SITE / 'images/hero-leticia-ternomarromsentada-sem-fundo.png').as_uri()}" class=a style="left:150px;top:700px;width:860px;filter:drop-shadow(0 24px 24px rgba(60,40,20,.35));z-index:7">
<div class='a ass' style="left:96px;right:96px;top:1600px;display:flex;justify-content:space-between;z-index:10"><span>Letícia Barros · OAB/ES 39.948</span><span style="color:{OURO_ESC}">Assista →</span></div>
""", faixas=(240, 1664))

PECAS = [("estilo-flagrante-capa", FLAGRANTE, 1080, 1920), ("estilo-moldura-viva-mito", MOLDURA, 1080, 1920),
         ("estilo-noticia-recorte", NOTICIA, 1080, 1440), ("estilo-palavra-de-ouro", PALAVRA, 1080, 1440),
         ("estilo-papel-e-ouro-recibo", PAPEL, 1080, 1440), ("estilo-verbete", VERBETE, 1080, 1440),
         ("estilo-frase", FRASE, 1080, 1440), ("estilo-pergunta", PERGUNTA, 1080, 1440),
         ("estilo-domingo-capa", DOMINGO, 1080, 1920)]


def main():
    from PIL import Image
    SAIDA.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for nome, html, w, h in PECAS:
            alvo = SAIDA / f"{nome}-{VERSAO}.jpg"
            if alvo.exists():
                raise SystemExit(f"{alvo.name} já existe: suba VERSAO para não sobrescrever")
            pg = b.new_page(viewport={"width": w, "height": h})
            arq = SAIDA / f"_{nome}.html"
            arq.write_text(html, encoding="utf-8")
            pg.goto(arq.as_uri())
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(700)
            png = SAIDA / f"_{nome}.png"
            pg.screenshot(path=str(png))
            Image.open(png).convert("RGB").save(alvo, quality=93)
            png.unlink(); arq.unlink(); pg.close()
            print("ok", alvo.name)
        b.close()


if __name__ == "__main__":
    main()
