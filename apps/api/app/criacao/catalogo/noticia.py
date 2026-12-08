"""Notícia: fato do dia, decisão judicial ou lei nova (pedido da Jessica, 08/12/2026: "coloque os formatos NOVOS NO
ORBIT, PARA QUE EU POSSA PRODUZIR DIRETO POR LA").

Dois desenhos de capa, escolhidos na prancha de 08/12 (https://claude.ai/artifact/41GT3Gg6dqd44E5rHvwQVU):
- **Agora** (B): foto em cima, faixa dourada "Agora · tema · data" e a manchete no café. Para fato quente do dia.
- **Recorte** (C, o escolhido): recorte de jornal com marca-texto e selo redondo (NOVO, DECISÃO, NOVA LEI).
  Para lei, decisão ou regra nova, quando há um trecho para mostrar.

Cada um sai como post único e como carrossel de 5 páginas: capa, o que aconteceu, a lei, o que você faz e o fecho
com o retrato real. Primeiro post publicado neste formato: instagram.com/p/DgsPcwIFslL (TRT-ES, 08/12/2026).
O Story "Post novo" avisa nos stories que a notícia saiu no feed (mostra a capa Agora em miniatura).
"""
from app.criacao.tipos import Estilo, campos

FAMILIA = "Notícia"
FOTO = "foto real do lugar ou da situação da notícia (ponto de ônibus, fórum, fila do INSS); sem marca, placa ou rosto conhecido"

CAPA_AGORA = (
    ("chapeu", "Faixa · tema", 26, "o assunto em 2 a 4 palavras, entra depois de 'Agora ·'. Ex.: 'Greve do Transcol'"),
    ("data", "Faixa · data", 14, "dia da notícia. Ex.: '08/12'"),
    ("titulo", "Manchete", 90, "o fato em uma frase de jornal; o trecho forte entre *asteriscos* sai em ouro. "
                               "Ex.: 'Justiça libera *contratar motoristas* para os ônibus rodarem'"),
)
CAPA_RECORTE = (
    ("jornal", "Recorte · cabeçalho", 28, "nome do 'jornal' no alto do recorte. Ex.: 'Diário do trabalhador'"),
    ("data", "Recorte · data", 14, "Ex.: 'Dez · 2026'"),
    ("titulo", "Manchete", 80, "o fato ou a regra nova, como título de jornal. Ex.: 'Greve de ônibus não está na lista de faltas justificadas'"),
    ("trecho", "Recorte · texto", 220, "2 ou 3 frases do 'jornal'; a parte que importa entre *asteriscos* sai com "
                                       "marca-texto. Ex.: 'A CLT lista as faltas que não podem ser descontadas. *Greve de "
                                       "transporte não aparece*, mas há saídas.'"),
    ("selo", "Selo · palavra", 9, "uma palavra: NOVO, DECISÃO, NOVA LEI, MUDOU, URGENTE"),
    ("selo_sub", "Selo · embaixo", 12, "Ex.: 'entenda'", False),
)
MIOLO = (
    ("fato_chapeu", "Pág. 2 · fonte e quando", 40, "quem decidiu e quando. Ex.: 'TRT-ES · decisão desta terça (8)'"),
    ("fato_titulo", "Pág. 2 · título", 40, "Ex.: 'O que a Justiça *decidiu hoje*'"),
    ("fato1", "Pág. 2 · fato 1", 140, "o contexto; *asteriscos* = negrito"),
    ("fato2", "Pág. 2 · fato 2", 140, "a decisão ou a mudança; *asteriscos* = marca-texto"),
    ("fato3", "Pág. 2 · fato 3", 140, "consequência ou detalhe importante", False),
    ("lei_titulo", "Pág. 3 · título", 40, "a pergunta jurídica. Ex.: 'Pode contratar *durante a greve?*'"),
    ("lei_texto1", "Pág. 3 · regra", 140, "a regra geral; *asteriscos* = destaque. Ex.: 'Em regra, *não*.'"),
    ("lei_texto2", "Pág. 3 · exceção", 180, "a exceção ou o porquê da decisão", False),
    ("lei_base", "Pág. 3 · base legal", 36, "lei e artigo, só com certeza. Ex.: 'Lei 7.783/89, art. 7º'"),
    ("lei_base2", "Pág. 3 · base legal 2", 36, "outra lei ou artigo, só com certeza", False),
    ("voce_titulo", "Pág. 4 · título", 40, "o que muda para quem lê. Ex.: 'E você, que *ficou no ponto?*'"),
    ("voce_texto", "Pág. 4 · texto", 170, "o que muda (ou não) na prática; prudente: 'pode ser questionado'"),
    ("check1", "Pág. 4 · passo 1", 46, "ação prática. Ex.: 'Avise a empresa cedo, por escrito'"),
    ("check2", "Pág. 4 · passo 2", 46, "ação prática"),
    ("check3", "Pág. 4 · passo 3", 46, "ação prática", False),
    ("fecho_titulo", "Fecho · título", 50, "Ex.: 'A decisão é provisória. *Pode mudar.*'"),
    ("fecho_texto", "Fecho · texto", 110, "Ex.: 'Sigo acompanhando a greve. Salve este post e mande para quem depende do Transcol.'"),
)
EX_AGORA = {"chapeu": "Greve do Transcol", "data": "08/12",
            "titulo": "Justiça libera *contratar motoristas* para os ônibus rodarem"}
EX_RECORTE = {"jornal": "Diário do trabalhador", "data": "Dez · 2026",
              "titulo": "Greve de ônibus não está na lista de faltas justificadas",
              "trecho": "A CLT, no art. 473, lista as faltas que não podem ser descontadas. *Greve de transporte não "
                        "aparece*, mas há saídas: convenção coletiva, trabalho de casa e compensação de horas.",
              "selo": "NOVO", "selo_sub": "entenda"}
EX_MIOLO = {
    "fato_chapeu": "TRT-ES · decisão desta terça (8)", "fato_titulo": "O que a Justiça *decidiu hoje*",
    "fato1": "A ordem de sexta, de manter *70% da frota no pico* e 60% no resto do dia, *não foi cumprida*.",
    "fato2": "Por isso, a relatora *autorizou a contratação emergencial e temporária* de trabalhadores.",
    "fato3": "Sem polícia na porta das garagens: quem responde é *o sindicato e seus diretores*.",
    "lei_titulo": "Pode contratar *durante a greve?*",
    "lei_texto1": "Em regra, *não*. A Lei de Greve proíbe trocar grevistas por substitutos.",
    "lei_texto2": "A exceção é quando o serviço essencial não é mantido. *Ônibus é serviço essencial*.",
    "lei_base": "Lei 7.783/89, art. 7º", "lei_base2": "arts. 9º, 10 e 11",
    "voce_titulo": "E você, que *ficou no ponto?*",
    "voce_texto": "A regra da falta não mudou: greve de ônibus *não está na lista de faltas justificadas*. "
                  "Mas o desconto pode ser questionado.",
    "check1": "Avise a empresa cedo, por escrito", "check2": "Guarde print do app e foto do ponto",
    "check3": "Peça para trabalhar de casa ou compensar",
    "fecho_titulo": "A decisão é provisória. *Pode mudar.*",
    "fecho_texto": "Sigo acompanhando a greve. Salve este post e mande para quem depende do Transcol.",
}
APOIO = ("apoio", "Rodapé da capa", 40, "chamada curta. Ex.: 'O que isso muda para você'", False)

ESTILOS = [
    Estilo(id="noticia_agora", familia=FAMILIA, nome="Notícia · Agora (fato do dia)", tema="escuro", usa_foto=True,
           foto_dica=FOTO,
           descricao="Foto do fato em cima, faixa dourada 'Agora · tema · data' com ponto vermelho e a manchete no "
                     "café. Para notícia quente: greve, enchente, decisão que saiu hoje.",
           campos=campos(*CAPA_AGORA, APOIO), exemplo={**EX_AGORA, "apoio": "O que isso muda para você"}),
    Estilo(id="noticia_recorte", familia=FAMILIA, nome="Notícia · Recorte de jornal", tema="escuro", usa_foto=False,
           foto_dica="",
           descricao="Recorte de jornal inclinado sobre o café, com marca-texto no trecho que importa e selo redondo "
                     "em ouro (NOVO, DECISÃO, NOVA LEI). Para lei, decisão ou regra nova.",
           campos=campos(*CAPA_RECORTE, APOIO), exemplo={**EX_RECORTE, "apoio": "O que isso muda na sua rotina"}),
    Estilo(id="car_noticia_agora", familia=FAMILIA, nome="Carrossel Notícia · Agora (5 páginas)", tema="escuro",
           usa_foto=True, foto_dica=FOTO, paginas=5, tipo_peca="carrossel",
           descricao="Capa 'Agora' com foto e faixa dourada, o que aconteceu, o que diz a lei, o que você faz "
                     "(checklist) e fecho com retrato. Modelo do post do TRT-ES de 08/12.",
           campos=campos(*CAPA_AGORA, *MIOLO), exemplo={**EX_AGORA, **EX_MIOLO}),
    Estilo(id="car_noticia_recorte", familia=FAMILIA, nome="Carrossel Notícia · Recorte (5 páginas)", tema="escuro",
           usa_foto=False, foto_dica="", paginas=5, tipo_peca="carrossel",
           descricao="Capa recorte de jornal com selo, o que aconteceu, o que diz a lei, o que você faz (checklist) e "
                     "fecho com retrato. Para lei ou decisão nova.",
           campos=campos(*CAPA_RECORTE, *MIOLO), exemplo={**EX_RECORTE, **EX_MIOLO}),
    Estilo(id="story_noticia", familia="Story", nome="Story · Post novo de notícia", formato="vertical",
           tipo_peca="story", acabamento=False, tema="escuro", usa_foto=True,
           foto_dica="a mesma foto da capa do post (vai numa miniatura da capa 'Agora')",
           descricao="Selo 'Post novo · Notícia', a chamada e a capa 'Agora' em miniatura, inclinada, com 'Já está no "
                     "feed'. Para avisar nos stories que a notícia saiu.",
           campos=campos(
               ("selo", "Selo", 24, "Ex.: 'Post novo · Notícia'"),
               ("chamada", "Chamada", 70, "o tema e o gancho; *asteriscos* = ouro. Ex.: 'Greve do Transcol: *o que a "
                                          "Justiça decidiu hoje*'"),
               *CAPA_AGORA,
               ("rodape", "Rodapé", 30, "Ex.: 'Já está no feed'", False),
           ),
           exemplo={"selo": "Post novo · Notícia", "chamada": "Greve do Transcol: *o que a Justiça decidiu hoje*",
                    **EX_AGORA, "rodape": "Já está no feed"}),
]
