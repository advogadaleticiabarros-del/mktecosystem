"""Palavra de Ouro (modelos B e vertical, docs/ESTILO_PALAVRA_DE_OURO.md) e Objeto em Cena (teste de 05/11/2026)."""
from app.criacao.tipos import Estilo, campos

PB = "objeto, mãos, silhueta ou detalhe; vai em preto e branco; sem marca de terceiros"

ESTILOS = [
    Estilo(
        id="pdo_rosto", familia="Palavra de Ouro", nome="Palavra de Ouro · Foto grande",
        descricao="Foto em preto e branco ocupando a parte de cima e a palavra em ouro na base, com a frase embaixo.",
        tema="escuro", usa_foto=True, foto_dica=PB,
        campos=campos(
            ("palavra", "Palavra de ouro", 11, "UMA palavra em caixa alta. Ex.: 'SALÁRIO'"),
            ("frase", "Frase", 22, "*asteriscos* = itálico. Ex.: 'tem *data.*'"),
            ("apoio", "Apoio", 110, "uma frase com a lei, se houver certeza"),
        ),
        exemplo={"palavra": "SALÁRIO", "frase": "tem *data.*",
                 "apoio": "Até o 5º dia útil do mês seguinte. CLT, art. 459, § 1º."},
    ),
    Estilo(
        id="pdo_vertical", familia="Palavra de Ouro", nome="Palavra de Ouro · Vertical",
        descricao="A palavra em ouro sobe na lateral, a foto em preto e branco fica à direita e o texto no alto. "
                  "Ex.: 'GRÁVIDA não é motivo.'",
        tema="escuro", usa_foto=True, foto_dica=PB,
        campos=campos(
            ("chapeu", "Chapéu", 20, "tema em caixa alta. Ex.: 'GESTANTE'"),
            ("palavra", "Palavra vertical", 9, "UMA palavra em caixa alta. Ex.: 'GRÁVIDA'"),
            ("frase", "Frase", 22, "*asteriscos* = itálico. Ex.: 'não é *motivo.*'"),
            ("apoio", "Apoio", 110, "uma frase com a lei, se houver certeza"),
        ),
        exemplo={"chapeu": "GESTANTE", "palavra": "GRÁVIDA", "frase": "não é *motivo.*",
                 "apoio": "A gravidez não é justo motivo para a rescisão do contrato. CLT, art. 391."},
    ),
    Estilo(
        id="pdo_perfil", familia="Palavra de Ouro", nome="Palavra de Ouro · Grito (perfil)",
        descricao="Rosto em preto e branco com luz de cinema, a palavra em ouro subindo na lateral e o texto no alto. "
                  "Versão A do 'GRITAR não é cobrar.'",
        tema="escuro", usa_foto=True, foto_dica="rosto de perfil ou gesto forte em fundo escuro; vai em preto e branco",
        campos=campos(
            ("chapeu", "Chapéu", 20, "tema em caixa alta. Ex.: 'ASSÉDIO MORAL'"),
            ("palavra", "Palavra vertical", 8, "UMA palavra. Ex.: 'GRITAR'"),
            ("frase", "Frase", 20, "*asteriscos* = itálico. Ex.: 'não é *cobrar.*'"),
            ("apoio", "Apoio", 90, "uma frase"),
        ),
        exemplo={"chapeu": "ASSÉDIO MORAL", "palavra": "GRITAR", "frase": "não é *cobrar.*",
                 "apoio": "Humilhação repetida no trabalho pode ser assédio moral."},
    ),
    Estilo(
        id="pdo_editorial", familia="Palavra de Ouro", nome="Palavra de Ouro · Grito (editorial)",
        descricao="Versão D, revista pela crítica de direção de arte: tudo alinhado num eixo, ouro só na palavra e no "
                  "chapéu, rosto menor e assinatura editorial.",
        tema="escuro", usa_foto=True, foto_dica="rosto de perfil ou gesto forte em fundo escuro; vai em preto e branco",
        campos=campos(
            ("chapeu", "Chapéu", 18, "caixa alta. Ex.: 'ASSÉDIO MORAL'"),
            ("palavra", "Palavra vertical", 8, "UMA palavra. Ex.: 'GRITAR'"),
            ("frase", "Frase", 18, "*asteriscos* = itálico. Ex.: 'não é *cobrar.*'"),
            ("apoio", "Apoio", 70, "duas frases curtas. Ex.: 'Cobrar resultados é legítimo. Humilhar, não.'"),
            ("apoio2", "Segunda linha", 60, "complemento curto", False),
        ),
        exemplo={"chapeu": "ASSÉDIO MORAL", "palavra": "GRITAR", "frase": "não é *cobrar.*",
                 "apoio": "Cobrar resultados é legítimo. Humilhar trabalhadores, não.",
                 "apoio2": "Abuso repetido pode configurar assédio moral."},
    ),
    Estilo(
        id="oc_pergunta", familia="Objeto em Cena", nome="Objeto em Cena · Te disseram",
        descricao="Foto real em cima, pergunta grande em serifa com fita dourada no trecho-chave e resposta embaixo. "
                  "Estilo em teste.",
        tema="escuro", usa_foto=True, foto_dica="objeto ou gesto real do tema, sem dados pessoais e sem marca",
        campos=campos(
            ("pergunta", "Pergunta", 60, "começo; *asteriscos* = itálico. Ex.: 'Te disseram que só tem *estabilidade* quem'"),
            ("fita", "Trecho na fita", 26, "fim da pergunta. Ex.: 'já avisou o patrão?'"),
            ("apoio", "Resposta", 130, "uma ou duas frases"),
            ("nota", "Nota", 60, "base legal e 'Cada caso precisa ser avaliado.'", False),
        ),
        exemplo={"pergunta": "Te disseram que só tem *estabilidade* quem", "fita": "já avisou o patrão?",
                 "apoio": "A empresa não saber da gravidez não tira o direito. O que conta é a gravidez já existir "
                          "na dispensa.",
                 "nota": "TST, Súmula 244, I. Cada caso precisa ser avaliado."},
    ),
    Estilo(
        id="oc_caderno", familia="Objeto em Cena", nome="Objeto em Cena · Caderno",
        descricao="Caderno com espiral dourada e o texto escrito nele: título, três itens e um conselho. Estilo em teste.",
        tema="claro", usa_foto=False, foto_dica="",
        campos=campos(
            ("chapeu", "Chapéu", 22, "caixa alta. Ex.: 'ASSÉDIO MORAL'"),
            ("titulo", "Título", 28, "Ex.: 'Humilhada no trabalho?'"),
            ("chamada", "Chamada", 16, "em itálico. Ex.: 'Comece por'"),
            ("fita", "Fita", 18, "Ex.: 'este caderno.'"),
            ("item1", "Item 1", 16, "Ex.: 'Data e hora'"), ("detalhe1", "Detalhe 1", 26, "Ex.: 'de cada episódio'"),
            ("item2", "Item 2", 16, "Ex.: 'O que foi dito'"), ("detalhe2", "Detalhe 2", 26, "Ex.: 'com as palavras exatas'"),
            ("item3", "Item 3", 16, "Ex.: 'Quem viu'"), ("detalhe3", "Detalhe 3", 26, "Ex.: 'ou quem ouviu'"),
            ("apoio", "Conselho", 90, "uma frase"),
        ),
        exemplo={"chapeu": "ASSÉDIO MORAL", "titulo": "Humilhada no trabalho?", "chamada": "Comece por",
                 "fita": "este caderno.", "item1": "Data e hora", "detalhe1": "de cada episódio",
                 "item2": "O que foi dito", "detalhe2": "com as palavras exatas", "item3": "Quem viu",
                 "detalhe3": "ou quem ouviu", "apoio": "Guarde também mensagens e e-mails. Anotar ajuda a provar."},
    ),
    Estilo(
        id="oc_voce_sabia", familia="Objeto em Cena", nome="Objeto em Cena · Cinta dourada",
        descricao="'Você sabia?' em etiqueta, frase com fita dourada, o objeto no centro e uma cinta dourada "
                  "atravessando a peça. Estilo em teste.",
        tema="escuro", usa_foto=True, foto_dica="um objeto do tema em close (relógio, carteira, documento), sem marca",
        campos=campos(
            ("etiqueta", "Etiqueta", 16, "Ex.: 'Você sabia?'"),
            ("titulo", "Título", 26, "Ex.: 'Ficar depois da hora'"),
            ("italico", "Itálico", 18, "Ex.: 'não é favor,'"),
            ("fita", "Fita", 18, "Ex.: 'é hora extra.'"),
            ("cinta", "Cinta", 70, "2 ou 3 frases curtas separadas por ' ✦ '. Ex.: 'NO MÍNIMO 50% A MAIS ✦ CF, ART. 7º, XVI'"),
        ),
        exemplo={"etiqueta": "Você sabia?", "titulo": "Ficar depois da hora", "italico": "não é favor,",
                 "fita": "é hora extra.", "cinta": "NO MÍNIMO 50% A MAIS ✦ CF, ART. 7º, XVI ✦ CLT, ART. 59"},
    ),
]
