"""Editorial de Reels de 02/01 a 28/02/2027 no visual 2027 (pedido da Jessica, 22/12/2026: "editorial novo a partir
de 02/01/2027", "novo, no visual 2027", "janeiro e fevereiro"). Monta o roteiro e a copy de cada Reels no formato do
módulo Roteiros do Orbit e confere as regras antes de enviar.

Séries (grade em vigor, docs/EDITORIAL_DO_FEED.md): Mito ou Lei seg/qua/sáb 19h, Flagrante ter/sex 19h,
Domingo com a Dra. dom 15h30 (gravado por ela). Capas no visual 2027 (producao/renovacao-2027/modelos/gerar_v3.py).
Nada aqui agenda publicação: os roteiros entram no Orbit como rascunho para a Jessica e a Dra. aprovarem."""
import re

BORDAO = "Esse é o perfil da Advogada Letícia Barros e aqui você encontra tudo sobre Direito Trabalhista."
FECHO_REELS = "Leia a legenda, siga o perfil e mande para quem precisa saber disso."
CONFERIR = "Dra.: conferir a base legal (escrita de memória) antes de aprovar."


def _legenda(texto: str, tags: list[str], trabalhista: bool) -> str:
    corpo = texto.strip()
    if trabalhista:
        corpo += "\n\n" + BORDAO
    return corpo + "\n\n" + " ".join(f"#{t}" for t in tags)


def _comentario(base: str, pergunta: str) -> str:
    return f"📚 Base legal: {base}.\n💬 {pergunta}"


def mito(data, codigo, afirmacao, veredito, resposta, explica, acao, legenda, base, pergunta, tags,
         trabalhista=True, obs=""):
    """Mito ou Lei (motor, 19h): roleta com a afirmação, carimbo, explicação em duas falas, o que fazer, fecho."""
    v = veredito.upper()
    return {
        "codigo": codigo, "data": data, "hora": "19:00", "serie": "mito-ou-lei", "titulo": afirmacao,
        "veredito": veredito, "capa": f"“{afirmacao}”  Mito ou Lei?", "gancho": f"{afirmacao}. Mito ou lei?",
        "cenas": [
            {"tempo": "0-3s", "tela": f"Roleta gira e para na frase: “{afirmacao}”", "fala": f"{afirmacao}. Mito ou lei?"},
            {"tempo": "3-6s", "tela": f"Carimbo {v} em ouro sobre a frase", "fala": resposta},
            {"tempo": "6-15s", "tela": "Frase-chave da explicação em destaque", "fala": explica[0]},
            {"tempo": "15-24s", "tela": "Citação da lei, traduzida", "fala": explica[1]},
            {"tempo": "24-31s", "tela": "O que fazer, em uma linha", "fala": acao},
            {"tempo": "31-35s", "tela": "Leia a legenda · Letícia Barros · OAB/ES 39.948", "fala": ""},
        ],
        "fechamento": FECHO_REELS, "legenda": _legenda(legenda, tags, trabalhista),
        "primeiro_comentario": _comentario(base, pergunta), "base_legal": base, "quem_grava": "motor",
        "duracao": "35s", "observacoes": " ".join(filter(None, [obs, CONFERIR])),
    }


def flagrante(data, codigo, titulo, hora_msg, quem, mensagem, pergunta_tela, resposta, explica, acao, legenda, base,
              pergunta, tags, trabalhista=True, obs=""):
    """Flagrante (motor, 19h): a mensagem chega fora de hora, a pergunta, a resposta da lei e o que fazer."""
    return {
        "codigo": codigo, "data": data, "hora": "19:00", "serie": "flagrante", "titulo": titulo, "veredito": "",
        "capa": f"{hora_msg} · {pergunta_tela}", "gancho": f"{quem}, às {hora_msg}: “{mensagem}”",
        "cenas": [
            {"tempo": "0-3s", "tela": f"Relógio {hora_msg} em ouro; a mensagem de {quem} chega no balão",
             "fala": ""},
            {"tempo": "3-6s", "tela": f"Pergunta grifada: “{pergunta_tela}”", "fala": pergunta_tela},
            {"tempo": "6-14s", "tela": "Resposta em uma linha", "fala": resposta},
            {"tempo": "14-24s", "tela": "Trecho da lei, traduzido", "fala": explica},
            {"tempo": "24-31s", "tela": "O que fazer", "fala": acao},
            {"tempo": "31-35s", "tela": "Leia a legenda · siga e compartilhe", "fala": ""},
        ],
        "fechamento": FECHO_REELS, "legenda": _legenda(legenda, tags, trabalhista),
        "primeiro_comentario": _comentario(base, pergunta), "base_legal": base, "quem_grava": "motor",
        "duracao": "35s", "observacoes": " ".join(filter(None, [obs, CONFERIR])),
    }


def domingo(data, codigo, titulo, capa, gancho, falas, legenda, base, pergunta, tags, trabalhista=True, obs=""):
    """Domingo com a Dra. (gravado por ela, 15h30): falas curtas para ela ler ou dizer com as próprias palavras."""
    tempos = ["0-4s", "4-14s", "14-26s", "26-38s", "38-50s", "50-60s"]
    return {
        "codigo": codigo, "data": data, "hora": "15:30", "serie": "domingo-com-a-dra", "titulo": titulo,
        "veredito": "", "capa": capa, "gancho": gancho,
        "cenas": [{"tempo": t, "tela": "", "fala": f} for t, f in zip(tempos, [gancho, *falas])],
        "fechamento": "Procure uma advogada de confiança se isso acontecer com você.",
        "legenda": _legenda(legenda, tags, trabalhista), "primeiro_comentario": _comentario(base, pergunta),
        "base_legal": base, "quem_grava": "dra", "duracao": "60s",
        "observacoes": " ".join(filter(None, [
            obs, "Gravar na vertical, rosto no terço de cima, luz de janela; pode falar com as próprias palavras.",
            CONFERIR])),
    }


PROIBIDO = [
    (r"—", "travessão"),
    (r"defici[eê]ncia", "a palavra deficiência (usar necessidades especiais)"),
    (r"\bex[- ]?(marido|mulher|esposa|companheir)|\bmeu ex\b|\bo ex\b", "a palavra ex (usar genitor)"),
    (r"\bnão é (só |apenas )?[^.!?\n]{1,40}[,:.] ?é ", "a fórmula não é X, é Y"),
    (r"vou ser (honesta|sincera)", "frase de efeito vetada"),
    (r"me chama|fale comigo|consulta gr[aá]tis|sem compromisso|eu te ajudo|analiso o seu caso", "oferta direta (OAB)"),
    (r"mergulh|desvend|no cenário atual|é fundamental", "vício de IA"),
]


def conferir(r: dict) -> list[str]:
    """Problemas do roteiro (lista vazia = pronto para enviar)."""
    erros = []
    leg = r["legenda"]
    if not 600 <= len(leg) <= 1200:
        erros.append(f"legenda com {len(leg)} caracteres (600 a 1200)")
    if len(re.findall(r"#\w+", leg)) > 5:
        erros.append("mais de 5 hashtags")
    textos = " ".join([leg, r["gancho"], r["capa"], r["fechamento"], r["primeiro_comentario"],
                       *[c["fala"] + " " + c["tela"] for c in r["cenas"]]])
    for padrao, nome in PROIBIDO:
        if re.search(padrao, textos, re.IGNORECASE):
            erros.append(nome)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}-[a-z0-9-]+", r["codigo"]) or not r["codigo"].startswith(r["data"]):
        erros.append("código fora do padrão AAAA-MM-DD-assunto")
    return erros
