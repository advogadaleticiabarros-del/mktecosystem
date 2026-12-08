"""Catálogo dos estilos que o módulo Criação desenha (os aprovados em docs/ESTILO_*.md).

Cada estilo diz quais textos a arte tem, o limite de cada um e como a IA deve escrevê-los.
Texto entre *asteriscos* sai em itálico na arte. O desenho de cada estilo fica em
`modelos/<id>.html`.
"""
from app.criacao.tipos import Campo, Estilo  # noqa: F401  (Campo é usado por quem importa daqui)


BASE: list[Estilo] = [
    Estilo(
        id="manchete_foto",
        familia="Manchete",
        nome="Manchete · foto",
        descricao="Título de jornal: foto forte em cima, fundo café embaixo, palavra em itálico grande e faixa dourada. "
                  "Padrão do estático avulso.",
        tema="escuro",
        usa_foto=True,
        foto_dica="pessoa ou objeto ligado ao tema, sem marca de terceiros e sem dados na imagem",
        campos=(
            Campo("chamada", "Chamada", 26, "começo da frase, leve. Ex.: 'Te disseram que só'"),
            Campo("destaque", "Palavra em destaque", 13, "uma ou duas palavras, sai enorme em itálico. Ex.: 'Gestantes'"),
            Campo("faixa", "Faixa dourada", 26, "continuação curta dentro da faixa. Ex.: 'que já avisaram têm'"),
            Campo("fecho", "Fecho", 14, "palavra final em itálico, pode ter '?'. Ex.: 'Estabilidade?'"),
        ),
        exemplo={"chamada": "Te disseram que só", "destaque": "Gestantes", "faixa": "que já avisaram têm",
                 "fecho": "Estabilidade?"},
    ),
    Estilo(
        id="manchete_papel",
        familia="Manchete",
        nome="Manchete · papel (pergunta clara)",
        descricao="Papel claro, foto do tema dissolvendo à direita, contexto curto e a pergunta grande em itálico café "
                  "com fio dourado. Clareia a grade.",
        tema="claro",
        usa_foto=True,
        foto_dica="pessoa ou objeto do tema; fica do lado direito e some no papel",
        campos=(
            Campo("contexto", "Contexto", 70, "a situação em uma frase curta. Ex.: 'Vivo com HIV.'"),
            Campo("pergunta", "Pergunta", 80, "a dúvida como o público escreve. Ex.: 'Sou obrigada a contar para a empresa?'"),
        ),
        exemplo={"contexto": "Vivo com HIV.", "pergunta": "Sou obrigada a contar para a empresa?"},
    ),
    Estilo(
        id="palavra_de_ouro",
        familia="Palavra de Ouro",
        nome="Palavra de Ouro",
        descricao="Uma palavra em ouro diz o tema, a foto em preto e branco dá a emoção e uma frase curta muda o "
                  "sentido da palavra. Ex.: 'GRITAR não é cobrar.'",
        tema="escuro",
        usa_foto=True,
        foto_dica="objeto, mãos, silhueta ou detalhe; nunca rosto em papel negativo; vai em preto e branco",
        campos=(
            Campo("chapeu", "Chapéu", 20, "tema em 1 a 3 palavras. Ex.: 'Jornada'"),
            Campo("palavra", "Palavra de ouro", 11, "UMA palavra em caixa alta. Ex.: 'HORA EXTRA'"),
            Campo("frase", "Frase", 22, "muda o sentido da palavra; a palavra-chave entre *asteriscos*. Ex.: 'se *paga.*'"),
            Campo("apoio", "Apoio", 120, "uma frase de explicação"),
            Campo("referencia", "Base legal", 30, "lei e artigo, só se tiver certeza. Ex.: 'CF, art. 7º, XVI'",
                  obrigatorio=False),
        ),
        exemplo={"chapeu": "Jornada", "palavra": "HORA EXTRA", "frase": "se *paga.*",
                 "apoio": "Com adicional de, no mínimo, 50% sobre a hora normal.", "referencia": "CF, art. 7º, XVI"},
    ),
    Estilo(
        id="verbete",
        familia="Verbete",
        nome="Verbete",
        descricao="A peça imita uma página de dicionário: termo, sílabas, definição numerada e exemplo. Fixa o "
                  "significado de um termo que o público usa sem entender.",
        tema="claro",
        usa_foto=True,
        foto_dica="figura simples do termo (objeto ou cena), sem filtro",
        campos=(
            Campo("termo", "Termo", 16, "o termo. Ex.: 'Justa causa'"),
            Campo("silabas", "Sílabas", 24, "separação silábica. Ex.: 'jus·ta cau·sa'"),
            Campo("classe", "Classe", 14, "ex.: 's.f.' ou 'loc. subst.'"),
            Campo("definicao", "Definição 1", 80, "definição curta, em linguagem simples"),
            Campo("definicao2", "Definição 2", 140, "o que a lei diz, com artigo"),
            Campo("exemplo", "Exemplo", 90, "frase de uso começando com 'Ex.:', em tese, sem caso real"),
            Campo("legenda_figura", "Legenda da figura", 30, "ex.: 'Fig. 1. Aviso de dispensa.'", obrigatorio=False),
        ),
        exemplo={"termo": "Justa causa", "silabas": "jus·ta cau·sa", "classe": "loc. subst.",
                 "definicao": "Falta grave que permite a demissão sem aviso prévio nem multa.",
                 "definicao2": "As hipóteses estão listadas no art. 482 da CLT. Fora delas, a dispensa é comum.",
                 "exemplo": "Ex.: Atraso isolado não é justa causa.", "legenda_figura": "Fig. 1. Carta de dispensa."},
    ),
    Estilo(
        id="papel_e_ouro",
        familia="Papel e Ouro",
        nome="Papel e Ouro",
        descricao="Diagramação de revista em papel claro, letra leve, bastante respiro e um único destaque em "
                  "marca-texto dourado.",
        tema="claro",
        usa_foto=True,
        foto_dica="foto editorial do tema, com ar e sem véu",
        campos=(
            Campo("chapeu", "Chapéu", 22, "seção em 1 a 3 palavras. Ex.: 'Direito da gestante'"),
            Campo("titulo", "Título", 44, "frase forte; a palavra-chave entre *asteriscos* sai em itálico"),
            Campo("destaque", "Marca-texto", 40, "o trecho que leva o marca-texto dourado"),
            Campo("apoio", "Apoio", 140, "explicação em 1 ou 2 frases, com a lei se houver certeza"),
        ),
        exemplo={"chapeu": "Direito da gestante", "titulo": "Avisar o patrão *não* é condição.",
                 "destaque": "A estabilidade vem da gravidez.",
                 "apoio": "Vale desde a confirmação da gravidez, mesmo que a empresa não saiba. ADCT, art. 10, II, b."},
    ),
]


def _catalogo() -> dict[str, Estilo]:
    from app.criacao.catalogo import (carrossel, diario, manchete, noticia, palavra_e_cena, papel_e_ouro, referencias,
                                      verticais)

    ordem = ["Manchete", "Notícia", "Linha diária", "Papel e Ouro", "Palavra de Ouro", "Verbete", "Objeto em Cena",
             "Referências", "Carrossel", "Clássicos", "Story", "Capa de Reels"]
    todos = [*BASE, *manchete.ESTILOS, *diario.ESTILOS, *papel_e_ouro.ESTILOS, *palavra_e_cena.ESTILOS,
             *referencias.ESTILOS, *carrossel.ESTILOS, *verticais.ESTILOS, *noticia.ESTILOS]
    todos.sort(key=lambda e: ordem.index(e.familia) if e.familia in ordem else len(ordem))  # estável: mantém a ordem
    return {e.id: e for e in todos}


ESTILOS: dict[str, Estilo] = _catalogo()


# De que ramo é cada estilo. Os de hoje foram feitos para a Dra. Letícia; cada cliente novo ganha os seus.
NICHO_DOS_ESTILOS: dict[str, str] = {e: "juridico" for e in ESTILOS}


def estilos_do_nicho(nicho: str) -> dict[str, Estilo]:
    """Os estilos que um cliente pode usar: só os do ramo dele (cliente novo começa vazio)."""
    return {k: e for k, e in ESTILOS.items() if NICHO_DOS_ESTILOS.get(k) == nicho}


def obter(estilo_id: str) -> Estilo:
    try:
        return ESTILOS[estilo_id]
    except KeyError as erro:
        raise ValueError(f"estilo desconhecido: {estilo_id}") from erro


def conferir_textos(estilo: Estilo, textos: dict) -> list[str]:
    """Avisos de campo vazio ou acima do limite (sem cortar o texto: quem decide é a pessoa)."""
    avisos = []
    for c in estilo.campos:
        valor = (textos.get(c.nome) or "").replace("*", "").strip()
        if c.obrigatorio and not valor:
            avisos.append(f"{c.rotulo}: está vazio.")
        elif len(valor) > c.limite:
            avisos.append(f"{c.rotulo}: {len(valor)} caracteres (o limite é {c.limite}); a letra vai diminuir.")
    return avisos
