"""Manchete, layouts 02 a 13 (docs/ESTILO_MANCHETE.md). O 01 é `manchete_foto`, em estilos.py."""
from app.criacao.tipos import Estilo, campos

F = "Manchete"
OBJETO = "um objeto que conte a história, fundo limpo, sem marca de terceiros"
PESSOA = "pessoa de costas, de perfil ou em cena (sem rosto em destaque), sem marca de terceiros"

ESTILOS = [
    Estilo(
        id="manchete_caderno", familia=F, nome="Manchete 02 · Caderno",
        descricao="Folha de caderno inclinada com espiral e caneta dourada. Para algo assinado, anotado ou documentado.",
        tema="claro", usa_foto=False, foto_dica="",
        campos=campos(
            ("linha", "Linha de cima", 24, "quem ou o quê, leve. Ex.: 'A gestante'"),
            ("titulo", "Título", 30, "frase forte em caixa alta. Ex.: 'NÃO LEU, MAS ASSINOU:'"),
            ("fecho", "Fecho", 18, "pergunta em itálico com sublinhado dourado. Ex.: 'e agora?'"),
            ("clausula1", "Cláusula de cima", 80, "texto miúdo de contrato no topo da folha, em caixa alta", False),
            ("clausula2", "Cláusula de baixo", 80, "texto miúdo de contrato no pé da folha, em caixa alta", False),
        ),
        exemplo={"linha": "A gestante", "titulo": "NÃO LEU, MAS ASSINOU:", "fecho": "e agora?",
                 "clausula1": "CLÁUSULA 1ª. PEDIDO DE DEMISSÃO. A EMPREGADA DECLARA, POR LIVRE E ESPONTÂNEA",
                 "clausula2": "CLÁUSULA 2ª. NADA MAIS HAVENDO A RECLAMAR, A EMPREGADA DÁ PLENA QUITAÇÃO"},
    ),
    Estilo(
        id="manchete_palavra", familia=F, nome="Manchete 03 · Palavra gigante",
        descricao="Palavra gigante em ouro no fundo, foto no meio e título em itálico na frente, com selo redondo. "
                  "Para um tema amplo da área.",
        tema="escuro", usa_foto=True, foto_dica=PESSOA,
        campos=campos(
            ("palavra_fundo", "Palavra do fundo", 9, "uma palavra em caixa alta. Ex.: 'TRABALHO'"),
            ("chamada", "Chamada", 24, "começo leve. Ex.: 'direito do'"),
            ("destaque", "Destaque", 14, "palavra final enorme em itálico. Ex.: 'Trabalho'"),
        ),
        exemplo={"palavra_fundo": "TRABALHO", "chamada": "direito do", "destaque": "Trabalho"},
    ),
    Estilo(
        id="manchete_lado", familia=F, nome="Manchete 04 · Pessoa ao lado",
        descricao="Foto da pessoa à direita e título empilhado à esquerda, com fio dourado e apoio. "
                  "Para identidade ou comportamento.",
        tema="escuro", usa_foto=True, foto_dica=PESSOA + "; a pessoa deve ficar do lado direito",
        campos=campos(
            ("chamada", "Chamada", 40, "contexto em caixa alta. Ex.: 'NO TRABALHO, PEDIRAM PARA'"),
            ("titulo", "Título", 30, "pergunta forte em caixa alta, 2 ou 3 linhas. Ex.: 'ALISAR O SEU CABELO?'"),
            ("apoio", "Apoio", 90, "resposta em uma frase"),
        ),
        exemplo={"chamada": "NO TRABALHO, PEDIRAM PARA", "titulo": "ALISAR O SEU CABELO?",
                 "apoio": "A lei proíbe discriminar para contratar ou manter alguém no emprego."},
    ),
    Estilo(
        id="manchete_faixa", familia=F, nome="Manchete 05 · Faixa em itálico",
        descricao="Frase no alto, faixa dourada em itálico, foto no centro e apoio embaixo. Pergunta com resposta curta.",
        tema="escuro", usa_foto=True, foto_dica=OBJETO,
        campos=campos(
            ("chamada", "Frase", 34, "começo da pergunta. Ex.: 'o amigo secreto da firma é'"),
            ("faixa", "Faixa dourada", 16, "fim da pergunta, em itálico. Ex.: 'obrigatório?'"),
            ("apoio", "Apoio", 110, "resposta em uma ou duas frases"),
        ),
        exemplo={"chamada": "o amigo secreto da firma é", "faixa": "obrigatório?",
                 "apoio": "A empresa pode convidar. Obrigar a participar e descontar do salário é outra história."},
    ),
    Estilo(
        id="manchete_pontilhado", familia=F, nome="Manchete 06 · Pontilhado",
        descricao="Papel pontilhado, título em duas partes, pílula escura e objeto inclinado. Para dinheiro e consumo.",
        tema="claro", usa_foto=True, foto_dica=OBJETO,
        campos=campos(
            ("titulo", "Título", 30, "primeira parte. Ex.: 'Um preço na prateleira,'"),
            ("italico", "Itálico", 24, "segunda parte, em itálico. Ex.: 'outro no caixa?'"),
            ("pilula", "Pílula", 36, "convite curto. Ex.: 'Entenda a regra e como reagir'"),
            ("referencia", "Base legal", 40, "lei e artigo, só se tiver certeza", False),
        ),
        exemplo={"titulo": "Um preço na prateleira,", "italico": "outro no caixa?",
                 "pilula": "Entenda a regra e como reagir", "referencia": "Lei 10.962/2004, art. 5º"},
    ),
    Estilo(
        id="manchete_voce_sabia", familia=F, nome="Manchete 08 · Você sabia?",
        descricao="'Você sabia?' em faixa, frase com sublinhado dourado, foto grande e fita curva com a palavra-tema. "
                  "Para uma proibição ou regra pouco conhecida.",
        tema="claro", usa_foto=True, foto_dica=OBJETO,
        campos=campos(
            ("frase", "Frase", 34, "começo. Ex.: 'Revista íntima não é rotina,'"),
            ("destaque", "Destaque", 18, "fim sublinhado em ouro. Ex.: 'é proibida'"),
            ("fita", "Palavra da fita", 18, "tema em caixa alta, repete na fita. Ex.: 'REVISTA ÍNTIMA'"),
        ),
        exemplo={"frase": "Revista íntima não é rotina,", "destaque": "é proibida", "fita": "REVISTA ÍNTIMA"},
    ),
    Estilo(
        id="manchete_numero", familia=F, nome="Manchete 09 · Número",
        descricao="Número grande, palavra repetida ao fundo e objeto na frente. Para um número ou direito pouco conhecido.",
        tema="claro", usa_foto=True, foto_dica=OBJETO,
        campos=campos(
            ("numero", "Número", 10, "o número com a unidade. Ex.: '3 DIAS:'"),
            ("linha", "Linha", 30, "complemento em caixa alta. Ex.: 'POR ANO, SEM DESCONTO,'"),
            ("linha_forte", "Linha forte", 40, "o direito, em caixa alta. Ex.: 'PARA EXAME PREVENTIVO DE CÂNCER.'"),
            ("referencia", "Base legal", 30, "lei e artigo, só se tiver certeza", False),
            ("palavra_fundo", "Palavra do fundo", 8, "palavra-tema em caixa alta, repetida ao fundo. Ex.: 'EXAME'"),
        ),
        exemplo={"numero": "3 DIAS:", "linha": "POR ANO, SEM DESCONTO,",
                 "linha_forte": "PARA EXAME PREVENTIVO DE CÂNCER.", "referencia": "CLT, art. 473, XII",
                 "palavra_fundo": "EXAME"},
    ),
    Estilo(
        id="manchete_anel", familia=F, nome="Manchete 10 · Café e anel",
        descricao="Foto em tons de café, anel dourado grande e frase no centro. Para uma situação constrangedora.",
        tema="escuro", usa_foto=True, foto_dica="cena ou objeto do tema; a foto vai em tons de café (nunca foto da Dra.)",
        campos=campos(
            ("linha", "Linha", 30, "começo leve. Ex.: 'Anotaram quantas vezes'"),
            ("forte", "Linha forte", 28, "a pergunta. Ex.: 'você foi ao banheiro?'"),
            ("apoio", "Apoio", 140, "uma ou duas frases de explicação"),
        ),
        exemplo={"linha": "Anotaram quantas vezes", "forte": "você foi ao banheiro?",
                 "apoio": "Controle assim pode ser considerado abuso. A Justiça do Trabalho já analisou casos assim."},
    ),
    Estilo(
        id="manchete_celular", familia=F, nome="Manchete 11 · Celular",
        descricao="Mãos segurando o celular, com o título dentro da tela. Para rede social e mensagens.",
        tema="escuro", usa_foto=True, foto_dica="mãos segurando celular ou cena com celular, tela sem marca",
        campos=campos(
            ("rotulo", "Rótulo da tela", 16, "em caixa alta. Ex.: 'NOVO STORY'"),
            ("titulo", "Título", 30, "Ex.: 'Seu story pode virar'"),
            ("destaque", "Destaque", 12, "palavra em itálico na faixa dourada. Ex.: 'prova'"),
            ("apoio", "Apoio", 70, "uma frase curta"),
        ),
        exemplo={"rotulo": "NOVO STORY", "titulo": "Seu story pode virar", "destaque": "prova",
                 "apoio": "Foto, comentário e mensagem podem entrar no processo."},
    ),
    Estilo(
        id="manchete_familia", familia=F, nome="Manchete 12 · Família",
        descricao="Fundo escuro, pessoa à direita, título em itálico com a segunda linha em ouro. Para família e gerações.",
        tema="escuro", usa_foto=True, foto_dica=PESSOA + "; a pessoa deve ficar do lado direito",
        campos=campos(
            ("titulo", "Título", 20, "primeira linha em itálico. Ex.: 'Avó também'"),
            ("titulo_ouro", "Linha em ouro", 24, "segunda linha. Ex.: 'pode pagar pensão?'"),
            ("apoio1", "Apoio 1", 24, "caixa alta. Ex.: 'QUANDO OS PAIS'"),
            ("apoio2", "Apoio 2 (negrito)", 26, "caixa alta. Ex.: 'NÃO CONSEGUEM ARCAR,'"),
            ("apoio3", "Apoio 3", 26, "caixa alta. Ex.: 'A LEI PREVÊ UM CAMINHO.'"),
        ),
        exemplo={"titulo": "Avó também", "titulo_ouro": "pode pagar pensão?", "apoio1": "QUANDO OS PAIS",
                 "apoio2": "NÃO CONSEGUEM ARCAR,", "apoio3": "A LEI PREVÊ UM CAMINHO."},
    ),
    Estilo(
        id="manchete_mito", familia=F, nome="Manchete 13 · Mito ou Realidade?",
        descricao="Título, faixa 'Mito ou Realidade?' e foto em faixa larga, com a resposta embaixo. Dúvida de sim ou não.",
        tema="claro", usa_foto=True, foto_dica=OBJETO,
        campos=campos(
            ("titulo", "Título", 18, "assunto em itálico. Ex.: 'Doar sangue'"),
            ("linha", "Pergunta", 28, "resto da pergunta; *asteriscos* = itálico. Ex.: '*dá* folga no trabalho?'"),
            ("apoio", "Resposta", 110, "a resposta em uma frase"),
        ),
        exemplo={"titulo": "Doar sangue", "linha": "*dá* folga no trabalho?",
                 "apoio": "Dá: a lei prevê um dia de falta justificada a cada 12 meses."},
    ),
    Estilo(
        id="manchete_celular_ouro", familia=F, nome="Manchete · Celular dourado (sem foto)",
        descricao="Celular desenhado em ouro sobre café, com a mensagem e o título dentro da tela. Não precisa de foto.",
        tema="escuro", usa_foto=False, foto_dica="",
        campos=campos(
            ("cabeca", "Topo da tela", 22, "quem manda, em caixa alta. Ex.: 'MENSAGEM DO PAI'"),
            ("linha", "Mensagem", 50, "a frase recebida, com aspas. Ex.: '“Vou levar no Natal e no'"),
            ("palavra", "Palavra na faixa", 14, "fim da mensagem, em itálico. Ex.: 'Ano-Novo”'"),
            ("apoio", "Apoio", 120, "a resposta em uma ou duas frases"),
        ),
        exemplo={"cabeca": "MENSAGEM DO PAI", "linha": "“Vou levar no Natal e no", "palavra": "Ano-Novo”",
                 "apoio": "Pode, sem combinar? Depende do acordo de convivência. O que está nele vale para os dois."},
    ),
    Estilo(
        id="manchete_dias", familia=F, nome="Manchete · Dias de calendário",
        descricao="Título, faixa dourada e uma fileira de dias em cartões de papel, com os dias marcados em ouro. "
                  "Para prazos, folgas e jornadas. Não precisa de foto.",
        tema="claro", usa_foto=False, foto_dica="",
        campos=campos(
            ("titulo", "Título", 16, "em itálico. Ex.: '14 dias'"),
            ("linha", "Linha", 30, "complemento; *asteriscos* = itálico. Ex.: 'seguidos, *sem folga?*'"),
            ("faixa", "Faixa dourada", 24, "Ex.: 'Quando é a folga?'"),
            ("dias", "Quantos dias", 2, "número de 1 a 14. Ex.: '14'"),
            ("marcados", "Dias em ouro", 20, "'todos', um intervalo '6-7' ou lista '1,2,6'"),
            ("apoio", "Apoio", 110, "a resposta com a regra"),
        ),
        exemplo={"titulo": "14 dias", "linha": "seguidos, *sem folga?*", "faixa": "Quando é a folga?", "dias": "14",
                 "marcados": "todos",
                 "apoio": "Todo trabalhador tem direito a 24 horas seguidas de descanso por semana."},
    ),
]
