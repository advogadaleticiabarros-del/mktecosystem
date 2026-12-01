"""Formatos verticais 1080×1920: o Story de artigo e as capas de Reels (Flagrante e Mito ou Lei).

As capas não vão sozinhas para o feed: são a imagem de capa de um Reels. Por isso a peça fica com `tipo_peca`
"capa_reels" e não entra na grade ao ser aprovada; o Story entra como "story" (não ocupa o dia do feed).
"""
from app.criacao.tipos import Estilo, campos

CAPA = campos(
    ("tema", "Tema", 28, "o assunto em 2 a 4 palavras, caixa alta não precisa. Ex.: 'Atestado recusado'"),
    ("fala", "Fala no balão", 110, "a frase de quem pressiona, sem aspas. Ex.: 'Atestado de posto aqui não vale.'", False),
    ("pergunta", "Pergunta no marca-texto", 40, "curta, cabe em 1 ou 2 linhas. Ex.: 'Pode descontar?'"),
)
EXEMPLO_CAPA = {"tema": "Atestado recusado", "fala": "Atestado de posto aqui não vale.", "pergunta": "Pode descontar?"}
COMUM = dict(familia="Capa de Reels", formato="vertical", tipo_peca="capa_reels", acabamento=False, campos=CAPA,
             exemplo=EXEMPLO_CAPA)

ESTILOS = [
    Estilo(id="capa_textura", nome="Capa de Reels · Textura (oficial)", tema="escuro", usa_foto=False, foto_dica="",
           descricao="Café com fibra e luz dourada, tema, balão com a fala e a pergunta em marca-texto. "
                     "É a capa oficial do Flagrante desde 09/11.", **COMUM),
    Estilo(id="capa_clara", nome="Capa de Reels · Clara (padrão)", tema="claro", usa_foto=False, foto_dica="",
           descricao="Papel claro, balão escuro e pergunta em marca-texto. É a capa padrão do motor.", **COMUM),
    Estilo(id="capa_cafe", nome="Capa de Reels · Café", tema="escuro", usa_foto=False, foto_dica="",
           descricao="Fundo café liso, balão claro e pergunta em marca-texto.", **COMUM),
    Estilo(id="capa_dividida", nome="Capa de Reels · Dividida", tema="claro", usa_foto=False, foto_dica="",
           descricao="Tema e fala no café em cima, pergunta no papel embaixo.", **COMUM),
    Estilo(id="capa_cena", nome="Capa de Reels · Cena", tema="escuro", usa_foto=True,
           foto_dica="a cena do Reels (escritório, celular, mesa); vai desfocada e escurecida ao fundo",
           descricao="A cena do vídeo desfocada ao fundo, com tema, fala e pergunta por cima.", **COMUM),
    Estilo(
        id="capa_moldura_viva", familia="Capa de Reels", nome="Capa Moldura Viva (Mito ou Lei)", formato="vertical",
        tipo_peca="capa_reels", acabamento=False, tema="claro", usa_foto=True,
        foto_dica="foto real do tema com uma pessoa ou objeto bem no centro; nunca repetir foto de outra capa",
        descricao="Papel, 'Mito ou Lei?' em ouro, a foto numa moldura dourada saindo do quadro, a frase que circula e "
                  "os botões MITO ou LEI. Capa oficial do Mito ou Lei desde 10/11.",
        campos=campos(
            ("afirmacao", "Frase que circula", 90, "o boato, sem aspas, até 3 linhas. Ex.: 'Foi demitido, perdeu o 13º.'"),
            ("chapeu", "Canto superior", 20, "Ex.: 'Ouvi por aí'", False),
        ),
        exemplo={"afirmacao": "Foi demitido, perdeu o 13º.", "chapeu": "Ouvi por aí"},
    ),
    Estilo(
        id="story_artigo", familia="Story", nome="Story de artigo e série", formato="vertical", tipo_peca="story",
        acabamento=False, tema="escuro", usa_foto=True, foto_dica="foto forte do tema, pessoa no terço de cima",
        descricao="Foto em tela cheia, moldura fina com cantos dourados, chapéu, palavra ou número grande em ouro, "
                  "subtítulo em itálico, apoio com a lei e a chamada para o link.",
        campos=campos(
            ("chapeu", "Chapéu", 34, "caixa alta. Ex.: 'Aprovado no Senado'"),
            ("grande", "Palavra ou número grande", 12, "Ex.: 'Fim da 6x1'"),
            ("subtitulo", "Subtítulo", 60, "em itálico. Ex.: '40 horas e duas folgas por semana'"),
            ("apoio", "Apoio", 140, "o que muda e quando, em uma ou duas frases"),
            ("lei", "Base legal", 40, "Ex.: 'PEC 221/2019'", False),
            ("chamada", "Chamada", 30, "Ex.: 'Leia o artigo no link'", False),
        ),
        exemplo={"chapeu": "Aprovado no Senado", "grande": "Fim da 6x1", "subtitulo": "40 horas e duas folgas por semana",
                 "apoio": "O que muda, quando começa e o que fazer agora.", "lei": "PEC 221/2019",
                 "chamada": "Leia o artigo no link"},
    ),
]
