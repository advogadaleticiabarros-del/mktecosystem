"""Prova social: uma avaliação real do Google vira peça de feed ou de Stories (pedido de 09/12/2026).

Interface (a rota da Criação usa só isto):
    prova_social.e_prova_social(estilo_id)                 # o estilo é de prova social?
    estilo = prova_social.estilo(estilo_id, identidade)     # o modelo nas cores e fontes da conta
    textos = prova_social.textos(avaliacao, estilo)         # o que vai na arte, tirado da avaliação
    extra  = await prova_social.legenda(ia, textos, marca_nome, nicho, voz, pedido="")
    prova_social.resumo(estilo_id)                          # para a tela, sem precisar da identidade

Regras que moram aqui:
- O depoimento sai com as palavras da pessoa. Se for longo, vira um trecho cortado em frase inteira, com "…";
  a tela e a rota nunca deixam editar (`TRAVADOS`).
- Nome: primeiro nome + inicial do último sobrenome ("Mariana S."), pedido da Jessica.
- A arte segue a identidade de cada conta (`TenantConfig.identidade_visual`): fundo, texto e destaque saem das
  cores dela; títulos e corpo, das fontes dela. `identidade_visual.prova_social = {fundo, texto, destaque, tema}`
  fixa as cores à mão quando a escolha automática não agradar.
- Advocacia: a OAB proíbe depoimento de cliente na publicidade (Prov. 205/2021, art. 4º §2º e 5º §3º; CED art. 42 IV).
  A peça é feita, mas `conferir` (estudio.py) marca "bloqueia" e ela não pode ser aprovada nem publicada.
"""
import colorsys
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import quote_plus

from app.criacao.tipos import Estilo, campos

FAMILIA = "Prova social"
PREFIXO = "prova_social_"
IDS = {"feed": f"{PREFIXO}feed", "stories": f"{PREFIXO}stories"}
TRAVADOS = ("depoimento", "autor", "nota", "quando")  # vêm do Google; ninguém reescreve depoimento
LIMITE = {"feed": 360, "stories": 400}
MOTIVO_OAB = ("Advocacia não pode publicar depoimento de cliente (Provimento 205/2021, art. 4º §2º e 5º §3º; "
              "Código de Ética, art. 42 IV). A peça fica só para consulta.")

_MODELO = Path(__file__).parent / "modelos" / "prova_social.html"
_EMBUTIDAS = {"EB Garamond", "Inter", "Playfair Display"}  # já vão dentro da arte (arte._fontes_css)
_NAO_E_DESTAQUE = re.compile(r"whats|erro|error|alerta|aviso|sucesso|success|oferta|pre[cç]o|bot[aã]o|pink", re.I)
_DESTAQUE = ("destaque", "accent", "primaria", "primary", "principal", "assinatura", "marca", "dourado", "gold", "ros")


def e_prova_social(estilo_id: str | None) -> bool:
    return bool(estilo_id) and estilo_id in IDS.values()


def _formato(estilo_id: str) -> str:
    return "stories" if estilo_id == IDS["stories"] else "feed"


def _base(estilo_id: str, html: str = "") -> Estilo:
    formato = _formato(estilo_id)
    vertical = formato == "stories"
    return Estilo(
        id=estilo_id, familia=FAMILIA, tema="claro", usa_foto=False, foto_dica="", acabamento=False, html=html,
        nome="Prova social · Stories" if vertical else "Prova social · feed",
        descricao="Avaliação real do Google, com as palavras da pessoa, nas cores e fontes da marca.",
        formato="vertical" if vertical else "feed45", tipo_peca="story" if vertical else "estatico",
        campos=campos(
            ("depoimento", "Depoimento (do Google, não se edita)", LIMITE[formato], "Palavras de quem avaliou."),
            ("autor", "Quem avaliou", 40, "Primeiro nome e inicial."),
            ("nota", "Nota", 1, "De 1 a 5."),
            ("quando", "Quando", 20, "Mês e ano da avaliação.", False),
        ),
        exemplo={"depoimento": "Fui muito bem atendida do começo ao fim. Explicaram cada etapa com calma.",
                 "autor": "Mariana S.", "nota": "5", "quando": "nov. 2026"},
    )


def resumo(estilo_id: str) -> dict:
    return _base(estilo_id).resumo()


# ------------------------------------------------------------------ cores e fontes da conta

def _hex(valor) -> str | None:
    if isinstance(valor, dict):
        valor = valor.get("hex") or valor.get("valor") or valor.get("cor")
    if not isinstance(valor, str):
        return None
    v = valor.strip()
    if re.fullmatch(r"#[0-9a-fA-F]{3}", v):
        v = "#" + "".join(c * 2 for c in v[1:])
    return v.upper() if re.fullmatch(r"#[0-9a-fA-F]{6}", v) else None


def _rgb(h: str) -> tuple[float, float, float]:
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))  # type: ignore[return-value]


def _luz(h: str) -> float:
    def canal(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (canal(c) for c in _rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contraste(a: str, b: str) -> float:
    la, lb = sorted((_luz(a), _luz(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _saturacao(h: str) -> float:
    return colorsys.rgb_to_hls(*_rgb(h))[2]


def paleta(identidade: dict | None) -> dict:
    """Fundo, superfície, texto e destaque a partir das cores da conta. Texto sempre com contraste ≥ 7:1."""
    identidade = identidade or {}
    fixas = identidade.get("prova_social") if isinstance(identidade.get("prova_social"), dict) else {}
    cores = {str(k): h for k, v in (identidade.get("cores") or {}).items() if (h := _hex(v))}
    tema = "escuro" if fixas.get("tema") == "escuro" else "claro"
    ordem = sorted(cores.values(), key=_luz, reverse=(tema == "claro"))  # claro: do mais claro ao mais escuro
    fundo = _hex(fixas.get("fundo")) or (ordem[0] if ordem else ("#FAF7F2" if tema == "claro" else "#1E1B18"))
    texto = _hex(fixas.get("texto")) or (ordem[-1] if ordem else ("#1E1B18" if tema == "claro" else "#FAF7F2"))
    if contraste(fundo, texto) < 7:
        texto = "#1A1A1A" if tema == "claro" else "#FFFFFF"
    destaque = _hex(fixas.get("destaque"))
    if not destaque:
        candidatas = {k: h for k, h in cores.items() if not _NAO_E_DESTAQUE.search(k) and h not in (fundo, texto)}
        destaque = next((h for chave in _DESTAQUE for k, h in candidatas.items() if chave in k.lower()), None)
        if not destaque and candidatas:
            destaque = max(candidatas.values(), key=_saturacao)
        destaque = destaque or texto
    superficie = next((h for h in ordem[1:] if h not in (fundo, destaque) and contraste(h, texto) >= 7), fundo)
    return {"fundo": fundo, "superficie": superficie, "texto": texto, "destaque": destaque, "tema": tema}


def _nome_fonte(valor) -> str | None:
    if isinstance(valor, dict):
        valor = valor.get("familia") or valor.get("nome") or valor.get("fonte")
    if isinstance(valor, str) and re.fullmatch(r"[A-Za-z0-9 ]{2,40}", valor.strip()):
        return valor.strip()
    return None


def fontes(identidade: dict | None) -> dict:
    """Fonte de título e de corpo da conta (Playfair Display e Inter quando não houver)."""
    dadas = {str(k).lower(): f for k, v in ((identidade or {}).get("fontes") or {}).items() if (f := _nome_fonte(v))}

    def achar(*chaves: str) -> str | None:
        return next((f for c in chaves for k, f in dadas.items() if c in k), None)

    titulo = achar("titulo_grande", "titulo", "title", "display", "subtitulo") or "Playfair Display"
    corpo = achar("corpo", "texto", "body", "sans") or "Inter"
    return {"titulo": titulo, "corpo": corpo}


def _link_fontes(nomes) -> str:
    fora = sorted({n for n in nomes if n not in _EMBUTIDAS})
    if not fora:
        return ""
    familias = "&".join(f"family={quote_plus(n)}:ital,wght@0,400;0,500;0,600;1,400" for n in fora)
    return f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{familias}&display=block">'


def estilo(estilo_id: str, identidade: dict | None) -> Estilo:
    """O modelo de prova social já pintado com as cores e as fontes da conta."""
    if not e_prova_social(estilo_id):
        raise ValueError(f"Estilo de prova social desconhecido: {estilo_id}")
    p, f = paleta(identidade), fontes(identidade)
    html = _MODELO.read_text(encoding="utf-8")
    for chave, valor in {"FUNDO": p["fundo"], "SUPERFICIE": p["superficie"], "TEXTO": p["texto"],
                         "DESTAQUE": p["destaque"], "FONTE_TITULO": f["titulo"], "FONTE_CORPO": f["corpo"],
                         "LINK_FONTES": _link_fontes(f.values())}.items():
        html = html.replace(f"[[{chave}]]", valor)
    return _base(estilo_id, html)


# ------------------------------------------------------------------ textos da arte

def nome_curto(nome: str | None) -> str:
    """'Mariana Souza Lima' → 'Mariana L.'; nome só ou anônimo do Google → como der, sem sobrenome."""
    partes = [p for p in re.split(r"\s+", (nome or "").strip()) if p]
    if not partes or (nome or "").strip().lower() in ("anônimo", "anonimo", "a google user", "usuário do google"):
        return "Cliente"
    primeiro = partes[0].capitalize() if partes[0].islower() else partes[0]
    if len(partes) == 1:
        return primeiro[:40]
    return f"{primeiro} {partes[-1][0].upper()}."[:40]


def trecho(texto: str, limite: int) -> tuple[str, bool]:
    """O depoimento inteiro se couber; senão, até a última frase completa (ou palavra) com "…"."""
    limpo = re.sub(r"\s+", " ", (texto or "").replace("(Translated by Google)", "")).strip()
    limpo = limpo.split("(Original)")[0].strip()
    if len(limpo) <= limite:
        return limpo, False
    corte = limpo[: limite - 1]
    fim = max(corte.rfind(". "), corte.rfind("! "), corte.rfind("? "))
    if fim >= limite * 0.5:
        return corte[: fim + 1].rstrip() + " …", True
    return corte[: corte.rfind(" ")].rstrip(" ,;:") + "…", True


_MESES = ("jan.", "fev.", "mar.", "abr.", "maio", "jun.", "jul.", "ago.", "set.", "out.", "nov.", "dez.")


def _quando(iso: str | None) -> str:
    try:
        d = datetime.fromisoformat((iso or "").replace("Z", "+00:00"))
    except ValueError:
        return ""
    return f"{_MESES[d.month - 1]} {d.year}"


def textos(avaliacao: dict, estilo_ou_id) -> dict:
    """Campos da arte a partir da avaliação normalizada (presenca_google._normalizar_avaliacao)."""
    estilo_id = estilo_ou_id.id if isinstance(estilo_ou_id, Estilo) else estilo_ou_id
    depoimento, cortado = trecho(avaliacao.get("comentario", ""), LIMITE[_formato(estilo_id)])
    return {"depoimento": depoimento, "autor": nome_curto(avaliacao.get("autor")),
            "nota": str(max(1, min(5, int(avaliacao.get("nota") or 5)))), "quando": _quando(avaliacao.get("criada_em")),
            "_cortado": "1" if cortado else ""}


def avisos(estilo_ou_id, textos_da_peca: dict, nicho) -> list[dict]:
    """Avisos próprios da prova social (somados aos de `estudio.conferir`)."""
    estilo_id = estilo_ou_id.id if isinstance(estilo_ou_id, Estilo) else estilo_ou_id
    if not e_prova_social(estilo_id):
        return []
    saida = []
    if getattr(nicho, "id", "juridico") == "juridico":
        saida.append({"nivel": "bloqueia", "motivo": MOTIVO_OAB})
    if textos_da_peca.get("_cortado"):
        saida.append({"nivel": "atencao", "motivo": "O depoimento é longo: a arte mostra um trecho, cortado em frase "
                                                    "inteira, com \"…\". As palavras não mudaram."})
    return saida


# ------------------------------------------------------------------ legenda

PROMPT_LEGENDA = """\
Você escreve a legenda de Instagram de {marca} para um post de prova social: uma avaliação real que um cliente
deixou no Google. A arte já mostra a avaliação.
{voz}
{regras}

AVALIAÇÃO (é a fonte; não altere as palavras dela e não invente nada além dela):
Nota {nota} de 5, de {autor}: "{depoimento}"

Como escrever:
- Abra agradecendo {autor} de forma sincera e simples (só o primeiro nome).
- Em 2 ou 3 frases curtas, diga o que essa avaliação mostra do jeito de trabalhar, usando o que ela conta.
- Sem superlativo, sem "o melhor", sem prometer resultado, sem comparar com ninguém.
- Feche convidando quem já foi atendido a contar a experiência no Google também.
- De 400 a 900 caracteres; até 5 hashtags no fim.

Devolva JSON com exatamente estas chaves:
"legenda": str,
"primeiro_comentario": str (até 300 caracteres: "💬 " + uma pergunta de conversa; sem hashtag nem link),
"alt": str (até 200 caracteres: descreve a arte, avaliação de {nota} estrelas no Google e o começo do texto)"""


async def legenda(ia, textos_da_peca: dict, marca: str, nicho=None, voz: dict | None = None,
                  pedido: str = "", atual: dict | None = None) -> dict:
    """Legenda, primeiro comentário e texto alternativo. Se a IA falhar, sai um texto simples e correto."""
    voz = voz or {}
    voz_txt = ""
    if voz.get("principios") or voz.get("proibicoes"):
        voz_txt = "VOZ:\n" + "\n".join(f"- {p}" for p in voz.get("principios", [])) + "\nPROIBIÇÕES:\n" + \
                  "\n".join(f"- {p}" for p in voz.get("proibicoes", []))
    primeiro = textos_da_peca.get("autor", "Cliente").split(" ")[0]
    prompt = PROMPT_LEGENDA.format(marca=marca or "a marca", voz=voz_txt,
                                   regras=getattr(nicho, "regras_escrita", "") or "",
                                   nota=textos_da_peca.get("nota", "5"), autor=primeiro,
                                   depoimento=textos_da_peca.get("depoimento", ""))
    if pedido.strip():
        prompt += ("\n\nCORREÇÃO PEDIDA PELA USUÁRIA (mude só o que ela pede; o depoimento continua igual):\n"
                   + pedido.strip() + "\nTEXTO ATUAL:\n" + str(atual or {}))
    try:
        bruto = await ia.generate_json(prompt)
    except Exception:
        bruto = {}
    nota = textos_da_peca.get("nota", "5")
    reserva = {
        "legenda": (f"{primeiro}, muito obrigado por contar a sua experiência no Google. Cada avaliação mostra como "
                    "cuidamos de quem chega até aqui e ajuda outras pessoas a decidir com mais segurança.\n\n"
                    "Já passou por aqui? Conte como foi no Google também."),
        "primeiro_comentario": "💬 O que mais pesa para você na hora de escolher quem vai te atender?",
        "alt": f"Avaliação de {nota} estrelas no Google: \"{textos_da_peca.get('depoimento', '')[:120]}\"",
    }
    return {k: (str(bruto.get(k) or "").strip() or reserva[k]) for k in reserva}
