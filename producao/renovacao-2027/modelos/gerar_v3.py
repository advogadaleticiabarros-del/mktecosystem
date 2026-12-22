"""Artes v3 da renovação 2027 (22/12/2026), a partir da análise geral pedida pela Jessica ("Analise tudo" → "ok").

O que muda em relação à v2 (os arquivos v2 continuam guardados):
1. Nada de moldura ou quadro em volta de foto ("é brega", 21/12): Mito ou Lei e fecho do carrossel.
2. Nada de recorte da Dra. (reprovado em novembro): Pergunta usa retrato inteiro.
3. Frase sem a fórmula "não é X, é Y" (proibida no manual 2027).
4. Notícia com o texto real da lei no lugar das linhas cinzas; nada abaixo de 24 px.
5. Pergunta sem selo, monograma gigante nem barra que imita o Instagram.
6. Capa do carrossel clara (escuro só como acento: feed claro).
7. Assinatura igual em todas: "Letícia Barros · OAB/ES 39.948" no rodapé, ação à direita.
8. Escala do manual: 24 (rótulos) / 30 / 40 / 54 / 72 / 96 / 128; acima disso só o número ou a palavra de destaque.

Uso: python gerar_v3.py  →  pecas/*-v3.jpg (aborta se o arquivo já existir)"""
from playwright.sync_api import sync_playwright

from gerar_estilos import CAFE, FAIXA, FOTO, OURO_ESC, RETRATO, SAIDA, pagina

VERSAO = "v3"
VERSOES = {"estilo-domingo-capa": "v5",  # o Domingo já tem v3 (quadro) e v4
           # v4 (22/12): Pergunta com a foto esmaecendo à esquerda; Palavra sem "útil." sozinho na linha
           "estilo-pergunta": "v4", "estilo-palavra-de-ouro": "v4"}
APOIO = "#6B5848"

EXTRA = f"""<style>
.topo{{position:absolute;left:72px;right:72px;top:62px;display:flex;justify-content:space-between;font:600 24px/1 'Libre Franklin';letter-spacing:.16em;text-transform:uppercase;color:{OURO_ESC};z-index:10}}
.ass{{font-size:24px!important}}
.ouro-esc{{background:linear-gradient(100deg,#5E4718,#8C6B2C 30%,#C9A962 50%,#8C6B2C 70%,#6E521C);-webkit-background-clip:text;background-clip:text;color:transparent}}
.citacao{{position:absolute;left:72px;right:120px;border-left:4px solid #B8923F;padding:6px 0 6px 30px;font:italic 400 40px/1.3 'EB Garamond';z-index:10}}
.citacao b{{display:block;font:600 24px/1 'Libre Franklin';font-style:normal;letter-spacing:.16em;text-transform:uppercase;color:{OURO_ESC};margin-bottom:14px}}
.esmaece{{position:absolute;z-index:4}}
.esmaece img{{width:100%;height:100%;object-fit:cover;display:block}}
</style>"""


def rodape(acao="", x=72, topo=None):
    pos = f"top:{topo}px" if topo else "bottom:52px"
    lado = f"<span style='color:{OURO_ESC}'>{acao}</span>" if acao else ""
    return (f"<div class='a ass' style=\"left:{x}px;right:{x}px;{pos};display:flex;justify-content:space-between;"
            f"z-index:10\"><span>Letícia Barros · OAB/ES 39.948</span>{lado}</div>")


def foto_esmaecida(src, left, top, w, h, mascara, pos="50% 0"):
    junta = "-webkit-mask-composite:source-in;mask-composite:intersect;" if mascara.count("gradient") > 1 else ""
    return (f"<div class=esmaece style=\"left:{left}px;top:{top}px;width:{w}px;height:{h}px;-webkit-mask:{mascara};"
            f"mask:{mascara};{junta}\"><img src=\"{src}\" style=\"object-position:{pos}\"></div>")


# 1. Flagrante (capa do Reels): só escala e rodapé
FLAGRANTE = pagina(1080, 1920, "#E9DABD", "cetim fib brilho", EXTRA + f"""
<div class='a k' style="left:96px;top:300px;z-index:10">Flagrante · Mensagem fora do horário</div>
<div class='a ser ouro' style="left:84px;top:350px;font-size:300px;line-height:1;font-weight:500;z-index:10">23:47</div>
<div class=a style="left:96px;top:740px;width:700px;background:#FBFAF7;border-radius:34px 34px 34px 8px;padding:30px 36px;box-shadow:0 24px 44px -24px rgba(60,40,20,.5);z-index:10">
  <div style="font:600 24px/1 'Libre Franklin';color:{OURO_ESC};letter-spacing:.06em;margin-bottom:14px">Chefe</div>
  <div style="font:400 40px/1.3 'Libre Franklin'">Viu o que eu mandei? Preciso pra amanhã cedo.</div>
  <div style="font:500 24px/1 'Libre Franklin';color:{APOIO};text-align:right;margin-top:12px">23:47</div>
</div>
<div class='a ser' style="left:96px;top:1150px;width:880px;font:italic 500 96px/1.05 'EB Garamond';z-index:10"><span class=mk>Tem que responder?</span></div>
<div class=fio style="left:96px;top:1500px;width:140px"></div>
{rodape("Assista →", 96, 1560)}
""", faixas=(240, 1664))

# 2. Mito ou Lei: sem moldura; a foto ocupa a largura e esmaece no papel em cima e embaixo
MASC_MITO = "linear-gradient(180deg,transparent 0,#000 140px,#000 560px,transparent 760px)"
MITO = pagina(1080, 1920, "#F4EEE3", "fib brilho", EXTRA + f"""
<div class='a ser' style="left:96px;top:300px;font:italic 500 128px/1 'EB Garamond';z-index:10">Mito ou <span class=ouro>Lei?</span></div>
{foto_esmaecida(FOTO('12911213.jpg'), 0, 400, 1080, 800, MASC_MITO, "50% 22%")}
<div class='a ser' style="left:96px;right:96px;top:1210px;font:italic 400 54px/1.15 'EB Garamond';z-index:10">“Quem pede demissão perde as férias.”</div>
<div class=a style="left:96px;top:1390px;display:flex;gap:18px;font:700 30px/1 'Libre Franklin';letter-spacing:.12em;z-index:10">
  <span style="border:3px solid {CAFE};padding:20px 38px">MITO</span>
  <span style="background:{FAIXA};padding:23px 41px">LEI</span></div>
{rodape("Assista →", 96, 1560)}
""", faixas=(240, 1664))

# 3. Notícia Recorte: texto real da Lei 14.611/2023 (arts. 2º e 5º) no lugar das linhas cinzas
NOTICIA = pagina(1080, 1440, "#F2E6D0", "linho", EXTRA + f"""
<div class=topo><span>Letícia Barros · Notícia</span><span style="color:{CAFE}">Lei 14.611/2023</span></div>
<div class=a style="left:86px;top:140px;width:900px;height:700px;background:#FCFAF4;transform:rotate(-2deg);box-shadow:0 30px 50px -30px rgba(60,40,20,.55);padding:40px 48px;z-index:5">
  <div style="font:600 24px/1 'Libre Franklin';letter-spacing:.16em;color:{APOIO};border-bottom:2px solid {CAFE};padding-bottom:12px">LEI Nº 14.611, DE 3 DE JULHO DE 2023</div>
  <div style="font:600 54px/1.06 'EB Garamond';margin:22px 0 18px">Igualdade salarial entre mulheres e homens</div>
  <div style="font:400 30px/1.38 'EB Garamond'">Art. 2º <span class=mk>A igualdade salarial e de critérios remuneratórios entre mulheres e homens</span> para a realização de trabalho de igual valor ou no exercício da mesma função <span class=mk>é obrigatória</span> e será garantida nos termos desta Lei.</div>
  <div style="font:400 30px/1.38 'EB Garamond';margin-top:16px;color:{APOIO}">Art. 5º Fica determinada a publicação semestral de relatórios de transparência salarial e de critérios remuneratórios pelas pessoas jurídicas de direito privado com 100 (cem) ou mais empregados (...)</div>
</div>
<div class=a style="left:830px;top:760px;width:180px;height:180px;border-radius:50%;background:{FAIXA};display:flex;align-items:center;justify-content:center;text-align:center;font:700 24px/1.1 'Libre Franklin';letter-spacing:.1em;transform:rotate(9deg);box-shadow:0 14px 26px -12px rgba(60,40,20,.6);z-index:8">LEI EM<br>VIGOR</div>
<div class='a ser' style="left:72px;top:960px;width:760px;font:500 96px/1.0 'EB Garamond';z-index:10">Mesma função, <i>mesmo salário.</i></div>
<div class=a style="left:72px;top:1180px;width:720px;font:400 30px/1.4 'Libre Franklin';z-index:10">Empresas com 100 ou mais empregados publicam um relatório de transparência salarial a cada seis meses.</div>
{rodape("Leia a legenda →")}
""")

# 4. Palavra de Ouro: escala e rodapé
PALAVRA = pagina(1080, 1440, "#F6F5F1", "fib", EXTRA + f"""
<div class=topo style="left:96px"><span>Letícia Barros</span></div>
<div class='a ser ouro' style="left:90px;top:120px;font-size:212px;line-height:1;font-weight:500;letter-spacing:.01em;z-index:10">SALÁRIO</div>
<div class=fio style="left:0;right:0;top:400px;height:5px"></div>
<img src="{FOTO('8719576.jpg')}" class=a style="left:0;top:405px;width:1080px;height:520px;object-fit:cover;object-position:50% 55%;filter:grayscale(1) sepia(.14) contrast(1.06);z-index:3">
<div class=fio style="left:0;right:0;top:925px;height:5px"></div>
<div class='a ser' style="left:96px;top:985px;width:900px;font:500 96px/1.02 'EB Garamond';z-index:10">tem data:<br>até o <i style="font-weight:400">5º dia útil.</i></div>
<div class=a style="left:96px;top:1225px;width:820px;font:400 30px/1.4 'Libre Franklin';z-index:10">Depois disso, já é atraso. Art. 459, § 1º, da CLT.</div>
{rodape("", 96)}
""")

# 5. Papel e Ouro (recibo do 13º): escala e rodapé com nome
PAPEL = pagina(1080, 1440, "#F6F5F1", "verge", EXTRA + f"""
<div class=a style="left:96px;right:96px;top:70px;display:flex;justify-content:space-between;z-index:10"><span class=k style="color:{CAFE}">Letícia Barros</span><span class=k>Dezembro</span></div>
<div class=a style="left:96px;right:96px;top:112px;height:9px;border-top:2px solid #B8923F;border-bottom:2px solid #B8923F;z-index:10"></div>
<div class='a ser' style="left:96px;top:170px;width:880px;font:500 96px/1.0 'EB Garamond';letter-spacing:-.015em;z-index:10">Cadê a <i style="font-weight:400">segunda parcela?</i></div>
<div class=a style="left:250px;top:460px;width:700px;background:#FFFFFF;transform:rotate(1.6deg);padding:46px 52px 70px;box-shadow:0 30px 50px -28px rgba(60,40,20,.5);z-index:6;-webkit-mask:linear-gradient(#000 0 0) top/100% calc(100% - 22px) no-repeat,conic-gradient(from -45deg at bottom,#0000,#000 1deg 89deg,#0000 90deg) bottom/44px 22px repeat-x">
  <div style="font:700 24px/1 'Libre Franklin';letter-spacing:.2em;text-align:center;border-bottom:2px dashed #C9BBA3;padding-bottom:22px">RECIBO · 13º SALÁRIO</div>
  <div style="display:flex;justify-content:space-between;font:500 40px/1 'Libre Franklin';margin-top:40px"><span>1ª parcela</span><span style="flex:1;border-bottom:3px dotted #C9BBA3;margin:0 16px 8px"></span><span>até 30/11</span></div>
  <div style="display:flex;justify-content:space-between;font:500 40px/1 'Libre Franklin';margin-top:38px"><span>2ª parcela</span><span style="flex:1;border-bottom:3px dotted #C9BBA3;margin:0 16px 8px"></span><span class=mk>até 20/12</span></div>
  <div style="margin-top:46px;font:italic 400 40px/1.3 'EB Garamond';color:{APOIO}">Venceu ontem.</div>
</div>
<div class=a style="left:96px;top:1090px;width:520px;font:400 30px/1.42 'Libre Franklin';z-index:10">Se ainda não caiu, já está em atraso. Guarde o holerite.</div>
<div class=a style="left:96px;top:1240px;font:600 24px/1 'Libre Franklin';letter-spacing:.1em;color:{OURO_ESC};z-index:10">LEI 4.749/1965, ART. 1º</div>
{rodape("", 96)}
""")

# 6. Verbete: escala
VERBETE = pagina(1080, 1440, "#F6F5F1", "fib", EXTRA + f"""
<div class=a style="left:96px;right:96px;top:70px;display:flex;justify-content:space-between;align-items:flex-end;z-index:10"><span class=k>Dicionário</span><span class='ser ouro' style="font:500 96px/.8 'EB Garamond'">A</span></div>
<div class=a style="left:96px;right:96px;top:140px;height:9px;border-top:2px solid #B8923F;border-bottom:2px solid #B8923F;z-index:10"></div>
<div class='a ser' style="left:96px;top:186px;font:500 128px/1 'EB Garamond';letter-spacing:-.015em;z-index:10">aviso prévio</div>
<div class='a ser' style="left:96px;top:334px;font:italic 400 40px/1 'EB Garamond';color:{APOIO};z-index:10">a·vi·so pré·vi·o, <span style="color:{OURO_ESC}">s.m.</span></div>
<div class='a ser' style="left:96px;top:420px;width:880px;font:500 72px/1.08 'EB Garamond';z-index:10">1. O tempo de aviso antes do fim do contrato de trabalho.</div>
<div class=a style="left:96px;top:690px;width:500px;font:400 30px/1.45 'Libre Franklin';z-index:10"><b style="font-weight:600">2.</b> São 30 dias, mais 3 por ano trabalhado, até o limite de 90 (Lei 12.506/2011).</div>
<div class='a ser' style="left:96px;top:890px;width:500px;font:italic 400 40px/1.3 'EB Garamond';z-index:10">Ex.: quando a empresa dispensa, a jornada cai 2 horas por dia ou são 7 dias corridos de folga (art. 488 da CLT).</div>
<img src="{FOTO('6892909.jpg')}" class=a style="left:640px;top:690px;width:344px;height:440px;object-fit:cover;object-position:50% 40%;border:10px solid #FBFAF7;box-shadow:0 0 0 2px #C9A962,0 24px 40px -24px rgba(60,40,20,.5);z-index:6">
<div class=a style="left:640px;top:1150px;width:344px;font:500 24px/1.3 'Libre Franklin';color:{APOIO};z-index:10"><b style="font-weight:600;color:{CAFE}">Fig. 1.</b> A contagem dos dias.</div>
{rodape("", 96)}
""")

# 7. Frase: reescrita sem "não é X, é Y"
FRASE = pagina(1080, 1440, "#E9DABD", "cetim janela", EXTRA + f"""
<div class='a ser ouro' style="left:80px;top:60px;font-size:420px;line-height:1;z-index:10">“</div>
<div class=a style="left:96px;top:430px;width:860px;font:500 96px/1.08 'Playfair Display';letter-spacing:-.01em;z-index:10">Com atestado, a falta <i style="color:{OURO_ESC}">não sai do seu salário.</i></div>
<div class=fio style="left:96px;top:1010px;width:140px"></div>
<div class=a style="left:96px;top:1050px;font:500 30px/1.4 'Libre Franklin';z-index:10">Falta por doença comprovada é justificada.<br><span style="color:{APOIO}">Lei 605/1949, art. 6º, § 1º, “f”.</span></div>
{rodape("", 96)}
""")

# 8. Pergunta: retrato inteiro dela (sem recorte), sem selo, monograma ou barra falsa do Instagram
MASC_PERG = "linear-gradient(180deg,transparent 0,#000 260px,#000 100%),linear-gradient(90deg,transparent 0,#000 200px)"
PERGUNTA = pagina(1080, 1440, "#E9DABD", "cetim fib", EXTRA + f"""
{foto_esmaecida(RETRATO('escritorio-logo-blusa-branca.jpg'), 360, 300, 720, 1124, MASC_PERG, "50% 10%")}
<div class=topo><span>Letícia Barros</span><span>Direito do trabalho</span></div>
<div class=a style="left:72px;top:170px;width:640px;background:#FBFAF7;border-radius:30px 30px 30px 6px;padding:38px 42px 44px;box-shadow:0 26px 46px -24px rgba(60,40,20,.5);z-index:9">
  <div style="font:600 24px/1 'Libre Franklin';letter-spacing:.14em;text-transform:uppercase;color:{OURO_ESC};margin-bottom:20px">Me faça uma pergunta:</div>
  <div style="font:500 72px/1.06 'EB Garamond'">Trabalho de domingo a domingo. <i>Isso é permitido?</i></div>
</div>
<div class=a style="left:0;right:0;bottom:16px;height:150px;background:linear-gradient(180deg,transparent,rgba(233,218,189,.95) 60%);z-index:8"></div>
{rodape("Resposta na legenda →")}
""")

# 9. Domingo com a Dra.: v4 aprovada na estrutura; título passa a 128 (escala)
MASC_DOM = "linear-gradient(180deg,transparent 0,#000 230px,#000 840px,transparent 1000px)"
DOMINGO = pagina(1080, 1920, "#F7F0E2", "janela", EXTRA + f"""
<style>.janela{{opacity:.30!important;filter:sepia(.45) saturate(1.2)}}</style>
<div class=a style="left:96px;right:96px;top:298px;display:flex;justify-content:space-between;z-index:10"><span class=k style="color:{CAFE}">Domingo com a Dra.</span><span class=k>Hoje · 15h30</span></div>
<div class=a style="left:96px;right:96px;top:340px;height:9px;border-top:2px solid #B8923F;border-bottom:2px solid #B8923F;z-index:10"></div>
<div class='a ser' style="left:96px;top:380px;width:900px;font:500 128px/.98 'EB Garamond';letter-spacing:-.015em;z-index:10">O que entra na <i class=ouro style="font-weight:500">sua rescisão?</i></div>
{foto_esmaecida(RETRATO('estudio-claro-cadeira.jpg'), 0, 470, 1080, 1440, MASC_DOM)}
<div class=a style="left:96px;top:1480px;z-index:10;font:italic 400 40px/1.2 'EB Garamond'">Antes de assinar, <span style="color:{OURO_ESC}">eu explico.</span></div>
<div class=a style="left:96px;right:96px;top:1568px;display:flex;justify-content:space-between;align-items:center;z-index:10">
  <span class=ass>Letícia Barros · OAB/ES 39.948</span>
  <span style="background:{CAFE};padding:16px 30px;font:600 24px/1 'Libre Franklin';letter-spacing:.16em"><span class=ouro-cl>▶ ASSISTA</span></span></div>
""", faixas=(240, 1664))

# 10. Manchete (estático da interjornada): escala e rodapé com nome
MANCHETE = pagina(1080, 1440, "#F4ECDC", "verge", EXTRA + f"""
<div class=topo><span>Letícia Barros</span><span>Direito do trabalho</span></div>
<div class=a style="left:72px;top:140px;width:920px;font:500 128px/.98 'Playfair Display';letter-spacing:-.01em;z-index:10">Saiu às 23h.<br>Voltou às 7h.</div>
<div class=a style="left:56px;top:418px;padding:14px 26px 18px;background:linear-gradient(100deg,#B8923F,#E9D39A 30%,#F4E6B8 50%,#C9A962 75%,#A8873E);box-shadow:0 10px 24px -14px rgba(60,40,20,.6);transform:rotate(-1.2deg);z-index:11">
  <span style="font:italic 500 54px/1 'Playfair Display';color:{CAFE}">Faltaram 3 horas de descanso.</span></div>
<img src="{FOTO('7623555.jpg')}" class=a style="left:430px;top:600px;width:578px;height:640px;object-fit:cover;object-position:50% 62%;border:14px solid #FBFAF7;box-shadow:0 0 0 2px #C9A962,0 30px 50px -28px rgba(60,40,20,.55);transform:rotate(1.4deg);z-index:5">
<div class=a style="left:72px;top:640px;width:318px;font:400 30px/1.4 'Libre Franklin';z-index:10">A CLT garante <b style="font-weight:700">11 horas seguidas</b> de descanso entre uma jornada e outra.</div>
<div class=fio style="left:72px;top:920px;width:120px"></div>
<div class=a style="left:72px;top:946px;width:318px;font:italic 400 40px/1.2 'Playfair Display';z-index:10">Hora que falta vira hora extra.</div>
<div class=a style="left:72px;top:1130px;font:600 24px/1 'Libre Franklin';letter-spacing:.12em;color:{OURO_ESC};z-index:10">ART. 66 DA CLT</div>
{rodape("Leia a legenda →")}
""")

# 11. Carrossel da gestante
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
    longo = len(titulo) > 17
    return pagina(1080, 1440, fundo, textura, EXTRA + f"""
<div class=topo><span>Gestante no trabalho</span><span>{i + 2:02d}/07</span></div>
<div class='a ouro-esc' style="left:58px;top:120px;font:500 300px/1 'EB Garamond';letter-spacing:-.02em;z-index:10">{i + 1:02d}</div>
<div class='a ser' style="left:72px;top:470px;width:840px;font:500 96px/1.0 'EB Garamond';z-index:10">{titulo}</div>
<div class=fio style="left:72px;top:{700 if longo else 610}px;width:140px"></div>
<div class=a style="left:72px;top:{740 if longo else 650}px;width:800px;font:400 40px/1.42 'Libre Franklin';z-index:10">{texto}</div>
<div class=citacao style="top:1060px"><b>Na prática</b>{pratica}</div>
<div class='a ass' style="left:72px;right:72px;bottom:52px;display:flex;justify-content:space-between;z-index:10"><span style="color:{OURO_ESC};letter-spacing:.06em;text-transform:none">{base}</span><span>→</span></div>
""")


MASC_CAPA = "linear-gradient(180deg,#000 0,#000 640px,transparent 820px)"
CAPA = pagina(1080, 1440, "#F6F5F1", "fib", EXTRA + f"""
{foto_esmaecida(FOTO('6991886.jpg'), 0, 0, 1080, 820, MASC_CAPA, "50% 40%")}
<div class=a style="left:72px;top:62px;z-index:8;background:rgba(246,245,241,.92);padding:12px 18px;font:600 24px/1 'Libre Franklin';letter-spacing:.16em">LETÍCIA BARROS · 01/07</div>
<div class=a style="left:72px;top:800px;width:940px;z-index:10">
  <div class='ser ouro-esc' style="font:600 150px/.95 'EB Garamond';display:inline-block">5 direitos</div>
  <div class=ser style="font:500 72px/1.04 'EB Garamond';margin-top:12px">de quem está grávida e trabalha</div>
  <div class=ser style="font:italic 400 54px/1.2 'EB Garamond';color:{APOIO};margin-top:22px">e que a empresa não pode negar.</div>
</div>
{rodape("Arraste →")}
""")

MASC_FECHO = "linear-gradient(180deg,transparent 0,#000 220px,#000 100%),linear-gradient(90deg,transparent 0,#000 160px)"
FECHO = pagina(1080, 1440, "#F5F2EE", "fib", EXTRA + f"""
<div class=esmaece style="left:380px;top:240px;width:700px;height:1184px;-webkit-mask:{MASC_FECHO};-webkit-mask-composite:source-in;mask:{MASC_FECHO};mask-composite:intersect">
  <img src="{RETRATO('tablet-blazer-marrom.jpg')}" style="object-position:40% 0"></div>
<div class=topo><span>Letícia Barros</span><span>07/07</span></div>
<div class='a ser' style="left:72px;top:150px;width:560px;font:500 96px/1.0 'EB Garamond';z-index:10">Salve antes de <i style="color:{OURO_ESC}">contar no trabalho.</i></div>
<div class=fio style="left:72px;top:600px;width:140px"></div>
<div class=a style="left:72px;top:640px;width:340px;font:400 30px/1.42 'Libre Franklin';z-index:10">E mande para quem está esperando um bebê.</div>
<div class=a style="left:72px;top:1180px;width:340px;z-index:10">
  <div class=ser style="font:600 54px/1.1 'EB Garamond'">Letícia Barros</div>
  <div style="font:500 24px/1.5 'Libre Franklin';letter-spacing:.1em;color:{APOIO};margin-top:8px">ADVOGADA<br>OAB/ES 39.948</div>
</div>
""")

PECAS = [("estilo-flagrante-capa", FLAGRANTE, 1920), ("estilo-moldura-viva-mito", MITO, 1920),
         ("estilo-noticia-recorte", NOTICIA, 1440), ("estilo-palavra-de-ouro", PALAVRA, 1440),
         ("estilo-papel-e-ouro-recibo", PAPEL, 1440), ("estilo-verbete", VERBETE, 1440),
         ("estilo-frase", FRASE, 1440), ("estilo-pergunta", PERGUNTA, 1440),
         ("estilo-domingo-capa", DOMINGO, 1920), ("estatico-manchete-interjornada", MANCHETE, 1440),
         ("carrossel-gestante-1", CAPA, 1440)]
PECAS += [(f"carrossel-gestante-{i + 2}", pg_direito(i, *d), 1440) for i, d in enumerate(DIREITOS)]
PECAS += [("carrossel-gestante-7", FECHO, 1440)]


def main():
    from PIL import Image
    nomes = {n: SAIDA / f"{n}-{VERSOES.get(n, VERSAO)}.jpg" for n, _, _ in PECAS}
    import sys
    alvo = set(sys.argv[1:]) or set(nomes)
    if (existentes := [a.name for n, a in nomes.items() if n in alvo and a.exists()]):
        raise SystemExit(f"já existem: {existentes}; suba VERSAO para não sobrescrever")
    import sys
    so = set(sys.argv[1:])  # opcional: gerar só as peças nomeadas
    with sync_playwright() as p:
        b = p.chromium.launch()
        for nome, html, h in PECAS:
            if so and nome not in so:
                continue
            pg = b.new_page(viewport={"width": 1080, "height": h})
            arq = SAIDA / f"_{nome}.html"
            arq.write_text(html, encoding="utf-8")
            pg.goto(arq.as_uri())
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(700)
            png = SAIDA / f"_{nome}.png"
            pg.screenshot(path=str(png))
            Image.open(png).convert("RGB").save(nomes[nome], quality=93)
            png.unlink(); arq.unlink(); pg.close()
            print("ok", nomes[nome].name)
        b.close()


if __name__ == "__main__":
    main()
