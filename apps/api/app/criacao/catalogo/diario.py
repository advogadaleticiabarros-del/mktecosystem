"""Linha diária do feed (frase, pergunta e Mito ou Lei de nov/2026 a fev/2027, producao/estilos/manchete/
conteudo_planejado.py) e os clássicos de outubro que a Jessica manteve como oficiais (frase fosca e cartões de pergunta)."""
from app.criacao.tipos import Estilo, campos

PERGUNTA = ("pergunta", "Pergunta", 80, "a dúvida como o público escreve, em itálico. Ex.: 'Sou obrigada a contar para a empresa?'")

ESTILOS = [
    Estilo(
        id="feed_pergunta", familia="Linha diária", nome="Pergunta · escura",
        descricao="Foto do tema à direita dissolvendo no café, contexto curto e a pergunta grande em itálico.",
        tema="escuro", usa_foto=True, foto_dica="pessoa ou cena ligada à dúvida; a pessoa fica do lado direito",
        campos=campos(
            ("contexto", "Contexto", 70, "a situação em uma frase curta. Ex.: 'Vivo com HIV.'"),
            PERGUNTA,
        ),
        exemplo={"contexto": "Vivo com HIV.", "pergunta": "Sou obrigada a contar para a empresa?"},
    ),
    Estilo(
        id="feed_frase", familia="Linha diária", nome="Frase · papel claro",
        descricao="Papel pontilhado, frase de impacto em serifa e o fecho em faixa dourada inclinada.",
        tema="claro", usa_foto=False, foto_dica="",
        campos=campos(
            ("frase", "Frase", 90, "a primeira parte, afirmação forte. Ex.: 'Viver com HIV não tira direitos.'"),
            ("fecho", "Fecho na faixa", 50, "a virada, em itálico. Ex.: 'O preconceito é que é crime.'"),
        ),
        exemplo={"frase": "Viver com HIV não tira direitos.", "fecho": "O preconceito é que é crime."},
    ),
    Estilo(
        id="feed_mito", familia="Linha diária", nome="Mito ou Lei? · estático",
        descricao="Faixa 'Mito ou Lei?', a frase que circula entre aspas (riscada se for mito), carimbo do veredito, "
                  "explicação e a lei.",
        tema="escuro", usa_foto=False, foto_dica="",
        campos=campos(
            ("afirmacao", "Frase que circula", 90, "o boato, sem aspas. Ex.: 'Quem vive com HIV precisa contar para a empresa.'"),
            ("veredito", "Veredito", 6, "escreva MITO ou LEI"),
            ("explicacao", "Explicação", 170, "o que a lei diz, em uma ou duas frases"),
            ("lei", "Base legal", 60, "lei e artigo, só se tiver certeza", False),
        ),
        exemplo={"afirmacao": "Quem vive com HIV precisa contar para a empresa.", "veredito": "MITO",
                 "explicacao": "Revelar é escolha da pessoa. A empresa não pode exigir teste de HIV, e demitir por "
                               "causa da condição é crime.",
                 "lei": "Lei 12.984/2014; Portaria MTE 1.246/2010"},
    ),
    Estilo(
        id="classico_frase", familia="Clássicos", nome="Frase fosca (aspas)",
        descricao="Café aveludado, aspas douradas, frase em serifa com o trecho-chave em itálico dourado, moldura fina "
                  "e assinatura com monograma.",
        tema="escuro", usa_foto=False, foto_dica="",
        campos=campos(
            ("frase", "Frase", 120, "a frase inteira; o trecho-chave entre *asteriscos* sai em itálico dourado"),
        ),
        exemplo={"frase": "O 13º não é bônus. *É salário que você já trabalhou para receber.*"},
    ),
    Estilo(
        id="classico_pergunta_cartao", familia="Clássicos", nome="Pergunta · cartão claro",
        descricao="Papel dourado com selo, cartão 'Me faça uma pergunta' com a dúvida e a foto do tema subindo "
                  "por trás do cartão.",
        tema="claro", usa_foto=True, foto_dica="pessoa ou objeto ligado à pergunta, fundo limpo",
        campos=campos(
            ("rotulo", "Cabeçalho do cartão", 30, "Ex.: 'Me faça uma pergunta:'"),
            ("pergunta", "Pergunta", 110, "a dúvida em primeira pessoa, como o público escreve"),
        ),
        exemplo={"rotulo": "Me faça uma pergunta:",
                 "pergunta": "O banco mandou mensagem dizendo que vai encerrar minha conta. Ele pode fazer isso?"},
    ),
    Estilo(
        id="classico_pergunta_foto", familia="Clássicos", nome="Pergunta · cartão sobre foto",
        descricao="Foto em tela cheia, cartão de vidro escuro com faixa dourada, a pergunta em serifa e "
                  "'A resposta está na legenda'.",
        tema="escuro", usa_foto=True, foto_dica="cena do tema com a pessoa ao centro, luz quente",
        campos=campos(
            ("rotulo", "Faixa do cartão", 28, "caixa alta. Ex.: 'Me faça uma pergunta'"),
            ("pergunta", "Pergunta", 100, "a dúvida; *asteriscos* = itálico dourado"),
        ),
        exemplo={"rotulo": "Me faça uma pergunta",
                 "pergunta": "Quando cai a 1ª parcela do 13º? *A empresa pode pagar tudo só em dezembro?*"},
    ),
]
