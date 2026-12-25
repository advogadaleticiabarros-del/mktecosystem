"""Natal 2026 da Dra. Letícia (24/12/2026), no visual 2027 (Champagne, gelo e ouro; v3 de 22/12).

Pedido da Jessica: "criativo estático de Natal para o Instagram da Dra. Letícia, com a nova aparência, 3 variações
para escolher, em um deles uma árvore de Natal linda, posts claros mas dentro da identidade da Dra.; também 3
variações para Stories e status do WhatsApp. Acolhedor, em forma de agradecimento e simples, coisas curtas, com o
logotipo da Dra."

Três ideias, cada uma no feed (1080×1440) e no Stories/status (1080×1920, nada importante nos 250 px do topo e da base):
  arvore   foto real de uma árvore champagne e dourada (Pexels 19189126) esmaecendo no papel gelo
  presente cartão champagne amarrado com fita de ouro; o logotipo (selo café) faz o lacre no cruzamento
  palavra  Palavra de Ouro "NATAL" com faixa de foto de enfeite champagne (Pexels 14561651) e o selo dourado

Uso: python gerar_natal.py [nome ...]  →  pecas/natal-<formato>-<ideia>-v1.jpg (aborta se o arquivo já existir)"""
import sys
from pathlib import Path

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[0] / "renovacao-2027" / "modelos"))

from playwright.sync_api import sync_playwright  # noqa: E402

from gerar_estilos import CAFE, OURO_ESC, pagina  # noqa: E402
from gerar_v3 import APOIO, EXTRA, rodape  # noqa: E402

VERSAO = "v1"
SAIDA = AQUI / "pecas"
RAIZ = AQUI.parents[1]
FOTO = lambda n: (AQUI / "fotos" / n).as_uri()
SELO = (RAIZ / "logo" / "logo-sem-fundo.png").as_uri()      # selo dourado, fundo transparente
SELO_CAFE = (RAIZ / "logo" / "logo-800x800.png").as_uri()   # o mesmo selo com o miolo café

NATAL = EXTRA + f"""<style>
.selo{{position:absolute;z-index:12;filter:drop-shadow(0 10px 14px rgba(60,40,20,.28))}}
.lacre{{position:absolute;z-index:14;filter:drop-shadow(0 22px 26px rgba(46,37,32,.45)) drop-shadow(0 4px 6px rgba(46,37,32,.3))}}
.fita-v,.fita-h{{position:absolute;z-index:6}}
.fita-v{{top:0;bottom:0;width:84px;border-left:2px solid rgba(110,82,28,.55);border-right:2px solid rgba(110,82,28,.55);
  background:repeating-linear-gradient(0deg,rgba(255,250,230,.10) 0 1px,transparent 1px 4px),
  linear-gradient(90deg,#7A5C22,#C9A962 18%,#F4E6B8 42%,#E2C98A 56%,#B8923F 78%,#7A5C22);
  box-shadow:10px 0 22px -10px rgba(60,40,20,.45),-10px 0 22px -10px rgba(60,40,20,.45)}}
.fita-h{{left:0;right:0;height:84px;border-top:2px solid rgba(110,82,28,.55);border-bottom:2px solid rgba(110,82,28,.55);
  background:repeating-linear-gradient(90deg,rgba(255,250,230,.10) 0 1px,transparent 1px 4px),
  linear-gradient(180deg,#7A5C22,#C9A962 18%,#F4E6B8 42%,#E2C98A 56%,#B8923F 78%,#7A5C22);
  box-shadow:0 10px 22px -10px rgba(60,40,20,.45),0 -10px 22px -10px rgba(60,40,20,.45)}}
.etiqueta{{position:absolute;z-index:12;background:rgba(246,245,241,.94);padding:14px 20px;font:600 24px/1 'Libre Franklin';
  letter-spacing:.14em;text-transform:uppercase;color:{CAFE};box-shadow:0 10px 24px -16px rgba(60,40,20,.5)}}
</style>"""


def foto(src, left, top, w, h, mascara, img_w, img_l, img_t, extra=""):
    """Foto recortada à mão (largura, deslocamento) e esmaecida no papel pela máscara."""
    junta = "-webkit-mask-composite:source-in;mask-composite:intersect;" if mascara.count("gradient") > 1 else ""
    return (f"<div class=esmaece style=\"left:{left}px;top:{top}px;width:{w}px;height:{h}px;overflow:hidden;"
            f"-webkit-mask:{mascara};mask:{mascara};{junta}\"><img src=\"{src}\" style=\"position:absolute;"
            f"left:{img_l}px;top:{img_t}px;width:{img_w}px;height:auto;object-fit:fill;{extra}\"></div>")


def assinatura_cartao(top, x=72):
    return f"""
<div class=a style="left:{x}px;top:{top}px;z-index:10">
  <div class=ser style="font:italic 400 40px/1 'EB Garamond';color:{APOIO}">Com carinho,</div>
  <div class=ser style="font:600 54px/1.1 'EB Garamond';margin-top:18px">Letícia Barros</div>
  <div style="font:500 24px/1 'Libre Franklin';letter-spacing:.14em;color:{APOIO};margin-top:14px">ADVOGADA · OAB/ES 39.948</div>
</div>"""


# ── Ideia 1: a árvore ─────────────────────────────────────────────────────────────────────────────────────
ARVORE = "19189126.jpg"   # 2000×2999; árvore à esquerda (x 0..1150, y 370..2470), sofá branco à direita

FEED_ARVORE = pagina(1080, 1440, "#F6F5F1", "fib brilho", NATAL + f"""
{foto(FOTO(ARVORE), 0, 380, 1080, 1060, "linear-gradient(180deg,transparent 0,#000 270px,#000 100%)", 1080, 0, -170)}
<img class=selo src="{SELO}" style="left:72px;top:58px;width:116px">
<div class='a k' style="left:212px;top:104px;z-index:10">Natal · 2026</div>
<div class='a ser' style="left:72px;top:214px;font:500 128px/1 'EB Garamond';letter-spacing:-.015em;z-index:10">Feliz <i class=ouro style="font-weight:500">Natal.</i></div>
<div class='a ser' style="left:72px;top:372px;width:560px;font:italic 400 40px/1.28 'EB Garamond';z-index:10">Obrigada por cada história que você me confiou este ano.</div>
<div class=etiqueta style="right:72px;bottom:62px">Letícia Barros · OAB/ES 39.948</div>
""")

STORY_ARVORE = pagina(1080, 1920, "#F6F5F1", "fib brilho", NATAL + f"""
{foto(FOTO(ARVORE), 0, 720, 1080, 1200, "linear-gradient(180deg,transparent 0,#000 300px,#000 100%)", 1240, -10, -190)}
<img class=selo src="{SELO}" style="left:96px;top:282px;width:132px">
<div class=a style="left:254px;top:318px;z-index:10">
  <div class=k style="color:{CAFE}">Letícia Barros</div>
  <div style="font:500 24px/1 'Libre Franklin';letter-spacing:.14em;color:{APOIO};margin-top:12px">OAB/ES 39.948</div>
</div>
<div class='a ser' style="left:96px;top:480px;font:500 150px/1 'EB Garamond';letter-spacing:-.015em;z-index:10">Feliz <i class=ouro style="font-weight:500">Natal.</i></div>
<div class='a ser' style="left:96px;top:668px;width:640px;font:italic 400 54px/1.2 'EB Garamond';z-index:10">Obrigada por cada história que você me confiou este ano.</div>
""")

# ── Ideia 2: o presente (fita de ouro e lacre com o logotipo) ───────────────────────────────────────────────
FEED_PRESENTE = pagina(1080, 1440, "#E9DABD", "cetim brilho", NATAL + f"""
<div class=fita-v style="left:758px"></div>
<div class=fita-h style="top:978px"></div>
<img class=lacre src="{SELO_CAFE}" style="left:665px;top:885px;width:270px">
<div class='a k' style="left:72px;top:70px;z-index:10">Natal · 2026</div>
<div class='a ser' style="left:64px;top:190px;font:italic 500 150px/1 'EB Garamond';letter-spacing:-.02em;z-index:10">Obrigada</div>
<div class='a ser' style="left:72px;top:372px;width:600px;font:500 54px/1.12 'EB Garamond';z-index:10">por estar aqui em 2026.</div>
<div class=fio style="left:72px;top:560px;width:140px"></div>
<div class='a ser' style="left:72px;top:600px;font:500 72px/1 'EB Garamond';z-index:10">Feliz <i style="color:{OURO_ESC}">Natal.</i></div>
{assinatura_cartao(1130)}
""")

STORY_PRESENTE = pagina(1080, 1920, "#E9DABD", "cetim brilho", NATAL + f"""
<div class=fita-v style="left:758px"></div>
<div class=fita-h style="top:1178px"></div>
<img class=lacre src="{SELO_CAFE}" style="left:650px;top:1070px;width:300px">
<div class='a k' style="left:96px;top:300px;z-index:10">Natal · 2026</div>
<div class='a ser' style="left:86px;top:410px;font:italic 500 160px/1 'EB Garamond';letter-spacing:-.02em;z-index:10">Obrigada</div>
<div class='a ser' style="left:96px;top:604px;width:600px;font:500 72px/1.08 'EB Garamond';z-index:10">por estar aqui<br>em 2026.</div>
<div class=fio style="left:96px;top:830px;width:140px"></div>
<div class='a ser' style="left:96px;top:872px;font:500 72px/1 'EB Garamond';z-index:10">Feliz <i style="color:{OURO_ESC}">Natal.</i></div>
{assinatura_cartao(1340, 96)}
""")

# ── Ideia 3: Palavra de Ouro "NATAL" ────────────────────────────────────────────────────────────────────────
ENFEITE = "14561651.jpg"  # 2000×3000; bico-de-papagaio champagne e bola dourada em galho nevado

FEED_PALAVRA = pagina(1080, 1440, "#F6F5F1", "fib", NATAL + f"""
<div class=topo style="left:96px;right:96px"><span>Letícia Barros</span></div>
<div class='a ser ouro' style="left:84px;top:118px;font-size:262px;line-height:1;font-weight:500;letter-spacing:.02em;z-index:10">NATAL</div>
<div class=fio style="left:0;right:0;top:400px;height:5px"></div>
<img src="{FOTO(ENFEITE)}" class=a style="left:0;top:405px;width:1080px;height:520px;object-fit:cover;object-position:50% 52%;z-index:3">
<div class=fio style="left:0;right:0;top:925px;height:5px"></div>
<div class='a ser' style="left:96px;top:985px;width:900px;font:500 96px/1.02 'EB Garamond';z-index:10">é tempo de <i class=ouro style="font-weight:500">agradecer.</i></div>
<div class=a style="left:96px;top:1126px;width:820px;font:400 30px/1.42 'Libre Franklin';z-index:10">Obrigada por este ano.<br>Que o seu Natal tenha mesa cheia e casa em paz.</div>
<img class=selo src="{SELO}" style="left:846px;top:1232px;width:138px">
{rodape("", 96)}
""")

STORY_PALAVRA = pagina(1080, 1920, "#F6F5F1", "fib", NATAL + f"""
<div class='a k' style="left:96px;top:292px;z-index:10">Letícia Barros</div>
<div class='a ser ouro' style="left:82px;top:330px;font-size:272px;line-height:1;font-weight:500;letter-spacing:.02em;z-index:10">NATAL</div>
<div class=fio style="left:0;right:0;top:640px;height:5px"></div>
<img src="{FOTO(ENFEITE)}" class=a style="left:0;top:645px;width:1080px;height:560px;object-fit:cover;object-position:50% 52%;z-index:3">
<div class=fio style="left:0;right:0;top:1205px;height:5px"></div>
<div class='a ser' style="left:96px;top:1262px;width:900px;font:500 96px/1.02 'EB Garamond';z-index:10">é tempo de <i class=ouro style="font-weight:500">agradecer.</i></div>
<div class=a style="left:96px;top:1400px;width:900px;font:400 40px/1.36 'Libre Franklin';z-index:10">Obrigada por este ano.<br>Que o seu Natal tenha mesa cheia<br>e casa em paz.</div>
<img class=selo src="{SELO}" style="left:846px;top:1520px;width:138px">
{rodape("", 96, 1626)}
""")

# ── Opções 4 a 6 (24/12/2026, 2º pedido): "mais 3 versões parecidas com a primeira, a árvore verde com bolas vermelhas
# e douradas, laços vermelhos pequenos, laços dourados grandes e estrela dourada em cima". Nenhuma foto do banco
# gratuito tinha tudo isso: a árvore é desenhada em canvas por arvore.js (sem IA), no papel gelo da opção 1.
ARVORE_JS = (AQUI / "arvore.js").read_text(encoding="utf-8")


def arvore_desenhada(id_, left, top, w, h, cx, topo, base, meia, semente):
    return (f"<canvas id={id_} class=a style=\"left:{left}px;top:{top}px;z-index:4\"></canvas>"
            f"<script>arvore(document.getElementById('{id_}'),{{w:{w},h:{h},cx:{cx},topo:{topo},base:{base},"
            f"meia:{meia},semente:{semente}}});</script>")


def cabeca_feed():
    return f"""<script>{ARVORE_JS}</script>
<img class=selo src="{SELO}" style="left:72px;top:58px;width:116px">
<div class='a k' style="left:212px;top:104px;z-index:10">Natal · 2026</div>"""


def cabeca_story():
    return f"""<script>{ARVORE_JS}</script>
<img class=selo src="{SELO}" style="left:96px;top:282px;width:132px">
<div class=a style="left:254px;top:318px;z-index:10">
  <div class=k style="color:{CAFE}">Letícia Barros</div>
  <div style="font:500 24px/1 'Libre Franklin';letter-spacing:.14em;color:{APOIO};margin-top:12px">OAB/ES 39.948</div>
</div>"""


TITULO = "Feliz <i class=ouro style=\"font-weight:500\">Natal.</i>"

# 4: igual à opção 1, com a árvore à direita no lugar da foto
FEED_CLASSICA_1 = pagina(1080, 1440, "#F6F5F1", "fib brilho", NATAL + cabeca_feed() + f"""
<div class='a ser' style="left:72px;top:214px;font:500 128px/1 'EB Garamond';letter-spacing:-.015em;z-index:10">{TITULO}</div>
<div class='a ser' style="left:72px;top:372px;width:560px;font:italic 400 40px/1.28 'EB Garamond';z-index:10">Obrigada por cada história que você me confiou este ano.</div>
{arvore_desenhada("cv4", 0, 400, 1080, 1040, 690, 160, 840, 315, 11)}
{rodape("", 72)}
""")
STORY_CLASSICA_1 = pagina(1080, 1920, "#F6F5F1", "fib brilho", NATAL + cabeca_story() + f"""
<div class='a ser' style="left:96px;top:470px;font:500 150px/1 'EB Garamond';letter-spacing:-.015em;z-index:10">{TITULO}</div>
<div class='a ser' style="left:96px;top:650px;width:820px;font:italic 400 54px/1.2 'EB Garamond';z-index:10">Obrigada por cada história que você me confiou este ano.</div>
{arvore_desenhada("cv4s", 0, 780, 1080, 1140, 540, 210, 900, 390, 11)}
""")

# 5: árvore alta à direita, texto em coluna à esquerda
FEED_CLASSICA_2 = pagina(1080, 1440, "#F6F5F1", "fib brilho", NATAL + cabeca_feed() + f"""
<div class='a ser' style="left:72px;top:290px;font:500 128px/1.02 'EB Garamond';letter-spacing:-.015em;z-index:10">Feliz<br><i class=ouro style="font-weight:500">Natal.</i></div>
<div class='a ser' style="left:72px;top:590px;width:340px;font:italic 400 40px/1.28 'EB Garamond';z-index:10">Obrigada por estar aqui em 2026.</div>
{arvore_desenhada("cv5", 380, 60, 700, 1380, 360, 200, 1130, 300, 23)}
{rodape("", 72)}
""")
STORY_CLASSICA_2 = pagina(1080, 1920, "#F6F5F1", "fib brilho", NATAL + cabeca_story() + f"""
<div class='a ser' style="left:96px;top:560px;font:500 150px/1.02 'EB Garamond';letter-spacing:-.015em;z-index:10">Feliz<br><i class=ouro style="font-weight:500">Natal.</i></div>
<div class='a ser' style="left:96px;top:900px;width:380px;font:italic 400 54px/1.2 'EB Garamond';z-index:10">Obrigada por<br>estar aqui<br>em 2026.</div>
{arvore_desenhada("cv5s", 340, 250, 740, 1670, 400, 260, 1300, 320, 23)}
""")

# 6: árvore no centro, em cima; texto e selo embaixo, como cartão
FEED_CLASSICA_3 = pagina(1080, 1440, "#F6F5F1", "fib brilho", NATAL + f"""<script>{ARVORE_JS}</script>
<div class=topo><span>Letícia Barros</span><span>Natal · 2026</span></div>
{arvore_desenhada("cv6", 0, 0, 1080, 1000, 540, 200, 820, 300, 37)}
<div class='a ser' style="left:72px;top:992px;font:500 128px/1 'EB Garamond';letter-spacing:-.015em;z-index:10">{TITULO}</div>
<img class=selo src="{SELO}" style="left:862px;top:976px;width:146px">
<div class=a style="left:72px;top:1150px;width:760px;font:400 30px/1.42 'Libre Franklin';z-index:10">Que o seu Natal tenha mesa cheia e casa em paz.<br>Obrigada por este ano.</div>
{rodape("", 72)}
""")
STORY_CLASSICA_3 = pagina(1080, 1920, "#F6F5F1", "fib brilho", NATAL + f"""<script>{ARVORE_JS}</script>
<div class='a k' style="left:96px;top:292px;z-index:10">Letícia Barros</div>
<div class='a k' style="right:96px;top:292px;z-index:10">Natal · 2026</div>
{arvore_desenhada("cv6s", 0, 250, 1080, 1100, 540, 170, 870, 330, 37)}
<div class='a ser' style="left:96px;top:1300px;font:500 128px/1 'EB Garamond';letter-spacing:-.015em;z-index:10">{TITULO}</div>
<img class=selo src="{SELO}" style="left:842px;top:1282px;width:150px">
<div class=a style="left:96px;top:1456px;width:880px;font:400 40px/1.36 'Libre Franklin';z-index:10">Que o seu Natal tenha mesa cheia<br>e casa em paz. Obrigada por este ano.</div>
{rodape("", 96, 1626)}
""")

# ── Opções 7 a 9 (25/12/2026, 3º pedido): "E se fizer com um presépio? Bem bonito?" ──────────────────────────────
# 7 e 8 com foto real do Pexels esmaecendo no papel; 9 com o presépio em silhueta de ouro (presepio.svg, vetor feito à
# mão, sem IA), centrado como cartão.
PRESEPIO_LUZES = "10068742.jpg"   # 2000×3000, Doralin Tunas: presépio de madeira, pisca-pisca e pinhas, tons claros
SAGRADA_FAMILIA = "5989265.jpg"   # 2000×2414, Guilman: Maria, José com a lanterna e o Menino na palha
PRESEPIO_SVG = (AQUI / "presepio.svg").read_text(encoding="utf-8")


def cabeca_nome_feed():
    return f"""<img class=selo src="{SELO}" style="left:72px;top:58px;width:116px">
<div class=a style="left:212px;top:88px;z-index:10">
  <div class=k style="color:{CAFE}">Letícia Barros</div>
  <div style="font:500 24px/1 'Libre Franklin';letter-spacing:.14em;color:{APOIO};margin-top:12px">OAB/ES 39.948</div>
</div>"""


def cabeca_simples_story():
    return f"""<img class=selo src="{SELO}" style="left:96px;top:282px;width:132px">
<div class=a style="left:254px;top:318px;z-index:10">
  <div class=k style="color:{CAFE}">Letícia Barros</div>
  <div style="font:500 24px/1 'Libre Franklin';letter-spacing:.14em;color:{APOIO};margin-top:12px">OAB/ES 39.948</div>
</div>"""


def presepio_ouro(left, top, w):
    return f"<div class=a style=\"left:{left}px;top:{top}px;width:{w}px;z-index:5\">" + \
        PRESEPIO_SVG.replace('width="1000" height="900"', f'width="{w}" height="{round(w * .9)}"') + "</div>"


LATERAIS_FEED = ("linear-gradient(180deg,#000 0,#000 880px,transparent 1040px),"
                 "linear-gradient(90deg,transparent 126px,#000 300px,#000 790px,transparent 954px)")
LATERAIS_STORY = ("linear-gradient(180deg,transparent 230px,#000 300px,#000 1200px,transparent 1360px),"
                  "linear-gradient(90deg,transparent 57px,#000 250px,#000 800px,transparent 985px)")

# 7: igual à opção 1, com o presépio de madeira e luzes no lugar da árvore
FEED_PRESEPIO_1 = pagina(1080, 1440, "#F6F5F1", "fib brilho", NATAL + cabeca_nome_feed() + f"""
{foto(FOTO(PRESEPIO_LUZES), 0, 430, 1080, 1010, "linear-gradient(180deg,transparent 0,#000 250px,#000 100%)", 1190, -106, -370)}
<div class='a ser' style="left:72px;top:214px;font:500 128px/1 'EB Garamond';letter-spacing:-.015em;z-index:10">{TITULO}</div>
<div class='a ser' style="left:72px;top:372px;width:640px;font:italic 400 40px/1.28 'EB Garamond';z-index:10">Que a paz deste Natal chegue à sua casa.</div>
""")
STORY_PRESEPIO_1 = pagina(1080, 1920, "#F6F5F1", "fib brilho", NATAL + cabeca_simples_story() + f"""
{foto(FOTO(PRESEPIO_LUZES), 0, 720, 1080, 1200, "linear-gradient(180deg,transparent 0,#000 260px,#000 100%)", 1300, -166, -450)}
<div class='a ser' style="left:96px;top:470px;font:500 150px/1 'EB Garamond';letter-spacing:-.015em;z-index:10">{TITULO}</div>
<div class='a ser' style="left:96px;top:650px;width:820px;font:italic 400 54px/1.2 'EB Garamond';z-index:10">Que a paz deste Natal chegue à sua casa.</div>
""")

# 8: a Sagrada Família em foto inteira esmaecendo no papel, texto embaixo como cartão
FEED_PRESEPIO_2 = pagina(1080, 1440, "#F6F5F1", "fib brilho", NATAL + f"""
{foto(FOTO(SAGRADA_FAMILIA), 0, 0, 1080, 1040, LATERAIS_FEED, 828, 126, 0)}
<div class='a ser' style="left:72px;top:1000px;font:500 128px/1 'EB Garamond';letter-spacing:-.015em;z-index:10">{TITULO}</div>
<img class=selo src="{SELO}" style="left:862px;top:984px;width:146px">
<div class=a style="left:72px;top:1158px;width:760px;font:400 30px/1.42 'Libre Franklin';z-index:10">Obrigada por estar aqui em 2026.<br>Que o seu Natal seja de paz.</div>
{rodape("", 72)}
""")
STORY_PRESEPIO_2 = pagina(1080, 1920, "#F6F5F1", "fib brilho", NATAL + f"""
{foto(FOTO(SAGRADA_FAMILIA), 0, 0, 1080, 1360, LATERAIS_STORY, 928, 57, 240)}
<div class='a ser' style="left:96px;top:1330px;font:500 128px/1 'EB Garamond';letter-spacing:-.015em;z-index:10">{TITULO}</div>
<img class=selo src="{SELO}" style="left:842px;top:1312px;width:150px">
<div class=a style="left:96px;top:1484px;width:880px;font:400 40px/1.36 'Libre Franklin';z-index:10">Obrigada por estar aqui em 2026.<br>Que o seu Natal seja de paz.</div>
{rodape("", 96, 1626)}
""")

# 9: presépio em silhueta de ouro, centrado, com a estrela-guia
FEED_PRESEPIO_3 = pagina(1080, 1440, "#F6F5F1", "fib brilho", NATAL + f"""
<div class=topo><span>Letícia Barros</span><span>Natal · 2026</span></div>
{presepio_ouro(40, 50, 1000)}
<div class='a ser' style="left:0;right:0;top:890px;text-align:center;font:500 128px/1 'EB Garamond';letter-spacing:-.015em;z-index:10">{TITULO}</div>
<div class='a ser' style="left:0;right:0;top:1048px;text-align:center;font:italic 400 40px/1.28 'EB Garamond';z-index:10">Que a luz deste Natal encontre a sua casa.<br>Obrigada por este ano.</div>
<img class=selo src="{SELO}" style="left:482px;top:1190px;width:116px">
""")
STORY_PRESEPIO_3 = pagina(1080, 1920, "#F6F5F1", "fib brilho", NATAL + f"""
<div class='a k' style="left:96px;top:292px;z-index:10">Letícia Barros</div>
<div class='a k' style="right:96px;top:292px;z-index:10">Natal · 2026</div>
{presepio_ouro(0, 300, 1080)}
<div class='a ser' style="left:0;right:0;top:1210px;text-align:center;font:500 150px/1 'EB Garamond';letter-spacing:-.015em;z-index:10">{TITULO}</div>
<div class='a ser' style="left:0;right:0;top:1394px;text-align:center;font:italic 400 52px/1.24 'EB Garamond';z-index:10">Que a luz deste Natal<br>encontre a sua casa.</div>
<img class=selo src="{SELO}" style="left:480px;top:1548px;width:120px">
""")

PECAS = [("natal-feed-arvore", FEED_ARVORE, 1440), ("natal-feed-presente", FEED_PRESENTE, 1440),
         ("natal-feed-palavra", FEED_PALAVRA, 1440), ("natal-story-arvore", STORY_ARVORE, 1920),
         ("natal-story-presente", STORY_PRESENTE, 1920), ("natal-story-palavra", STORY_PALAVRA, 1920),
         ("natal-feed-classica-1", FEED_CLASSICA_1, 1440), ("natal-feed-classica-2", FEED_CLASSICA_2, 1440),
         ("natal-feed-classica-3", FEED_CLASSICA_3, 1440), ("natal-story-classica-1", STORY_CLASSICA_1, 1920),
         ("natal-story-classica-2", STORY_CLASSICA_2, 1920), ("natal-story-classica-3", STORY_CLASSICA_3, 1920),
         ("natal-feed-presepio-1", FEED_PRESEPIO_1, 1440), ("natal-feed-presepio-2", FEED_PRESEPIO_2, 1440),
         ("natal-feed-presepio-3", FEED_PRESEPIO_3, 1440), ("natal-story-presepio-1", STORY_PRESEPIO_1, 1920),
         ("natal-story-presepio-2", STORY_PRESEPIO_2, 1920), ("natal-story-presepio-3", STORY_PRESEPIO_3, 1920)]


def main():
    import os
    from PIL import Image
    global SAIDA
    rascunho = os.environ.get("RASCUNHO")  # pasta temporária para ajustes: não conta versão nem aborta
    if rascunho:
        SAIDA = Path(rascunho)
    SAIDA.mkdir(exist_ok=True)
    so = set(sys.argv[1:])
    alvo = [(n, html, h) for n, html, h in PECAS if not so or n in so]
    if not rascunho and (existentes := [f"{n}-{VERSAO}.jpg" for n, _, _ in alvo
                                        if (SAIDA / f"{n}-{VERSAO}.jpg").exists()]):
        raise SystemExit(f"já existem: {existentes}; suba VERSAO para não sobrescrever")
    with sync_playwright() as p:
        b = p.chromium.launch()
        for nome, html, h in alvo:
            pg = b.new_page(viewport={"width": 1080, "height": h})
            arq = SAIDA / f"_{nome}.html"
            arq.write_text(html, encoding="utf-8")
            pg.goto(arq.as_uri())
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(900)
            png = SAIDA / f"_{nome}.png"
            pg.screenshot(path=str(png))
            Image.open(png).convert("RGB").save(SAIDA / f"{nome}-{VERSAO}.jpg", quality=93)
            png.unlink(); arq.unlink(); pg.close()
            print("ok", f"{nome}-{VERSAO}.jpg")
        b.close()


if __name__ == "__main__":
    main()
