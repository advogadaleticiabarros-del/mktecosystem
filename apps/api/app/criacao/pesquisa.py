"""Pesquisa da Criação: do assunto a fatos concretos, cada um com a sua fonte.

Interface:
    pesquisa = await Pesquisadora(ia, web, noticias).pesquisar(tema, area)

Por que existe: uma busca só ("tema + lei") trazia páginas genéricas e, quando o plano do Tavily estourava, a IA
resumia de memória. Agora são várias buscas focadas (lei em site oficial, jurisprudência, dúvidas reais e notícias
recentes); cada uma pode falhar sem derrubar as outras. A IA é obrigada a devolver fatos com número, prazo,
requisito ou exceção, cada um ligado a uma fonte, e a pesquisa diz se ficou rasa.

`web` é o TavilyClient (ou qualquer objeto com `search`); `noticias` é o GoogleNewsRSS (sem chave, sem custo).
"""
import asyncio
import re
from dataclasses import dataclass
from datetime import date
from typing import Protocol
from urllib.parse import urlparse

OFICIAIS = ["planalto.gov.br", "gov.br", "tst.jus.br", "stj.jus.br", "stf.jus.br", "cnj.jus.br", "camara.leg.br",
            "senado.leg.br", "lexml.gov.br"]
_OFICIAL = re.compile(r"(\.|^)(gov|jus|leg|mp)\.br$", re.I)
MAX_FONTES = 14
MAX_PALAVRAS_AMPLO = 4  # "início do verão", "Natal", "volta às aulas": momento ou tema largo, não um recorte


def assunto_amplo(tema: str) -> bool:
    """Assunto em poucas palavras: a pesquisa liga ao ramo do perfil e foca em ganchos (pedido de 03/12/2026)."""
    return len(tema.split()) <= MAX_PALAVRAS_AMPLO


class BuscaWeb(Protocol):
    async def search(self, query: str, max_results: int = 5, topic: str = "general", days: int | None = None,
                     include_domains: list[str] | None = None) -> list[dict]: ...


class BuscaNoticias(Protocol):
    async def buscar(self, consulta: str, dias: int) -> list: ...


@dataclass(frozen=True)
class Consulta:
    texto: str
    oficial: bool = False  # só em sites .gov.br / .jus.br / .leg.br


# Onde a jurisprudência de cada área se decide (a busca de "como os tribunais aplicam" vai ao tribunal certo).
TRIBUNAIS = {"trabalh": "súmula OR tese OR jurisprudência TST", "previd": "tese OR tema STJ TNU STF",
             "famíl": "tese OR jurisprudência STJ", "famil": "tese OR jurisprudência STJ",
             "constitu": "STF tese repercussão geral OR ADI OR ADPF OR direito fundamental",
             "consum": "tese OR súmula STJ", "empres": "tese OR jurisprudência STJ"}


def consultas(tema: str, area: str) -> list[Consulta]:
    """Buscas focadas que cobrem o que um post precisa: a lei, como os tribunais aplicam e o que o público pergunta."""
    tema = tema.strip()
    tribunais = next((v for k, v in TRIBUNAIS.items() if k in area.lower()), "súmula OR tese OR jurisprudência TST STJ")
    return [
        Consulta(f"{tema} {'Constituição artigo' if 'constitu' in area.lower() else 'lei artigo'}", oficial=True),
        Consulta(f"{tema} {area} {tribunais}"),
        Consulta(f"{tema} posso tenho direito prazo requisitos exceções"),
    ]


PROMPT = """\
Você é {pesquisadora} de um perfil de Instagram de {area} no Brasil. O perfil já é cheio de post genérico na
concorrência; o nosso só se destaca com informação específica, que a pessoa não acha em qualquer lugar.
{perfil}Tema: "{tema}"
Hoje é {hoje}.{amplo}

FONTES (numeradas; as marcadas [OFICIAL] valem mais; use só o que for confiável; data quando houver):
{fontes}

Regras:
- Proibido frase genérica que serviria a qualquer tema ({proibido}). Se uma frase não tem dado concreto, corte.
- Cada fato precisa de pelo menos um dado concreto: número, prazo, percentual, valor de referência, requisito,
  exceção, nome de lei com artigo, súmula/tese ou data. E o número da fonte que o sustenta.
- Se o tema for amplo, ache os recortes mais específicos e menos óbvios (a exceção, o caso de borda, o erro comum).
- Nada inventado: se as fontes não trazem, a lista fica menor. Base legal e jurisprudência só com certeza.
- Português do Brasil, linguagem simples.

Devolva JSON:
{{"resumo": str (3 ou 4 frases, todas com dado concreto),
  "fatos": [{{"fato": str, "fonte": int}}] (5 a 10),
  "base_legal": [{{"lei": str (ex.: "CLT, art. 482"), "o_que_diz": str}}],
  "jurisprudencia": [{{"referencia": str (ex.: "TST, Súmula 244, III"), "o_que_decide": str, "fonte": int}}],
  "novidades": [str] (o que mudou ou foi decidido nos últimos meses, com a data; vazio se nada),
  "mitos": [{{"mito": str, "verdade": str}}] (crenças erradas comuns sobre o tema),
  "situacoes": [str] (3 a 5 cenas concretas do dia a dia em que isso acontece),
  "perguntas": [str] (3 a 5 perguntas como o público escreve nos comentários),
  "pontos": [str] (4 a 6 ângulos de post, cada um um gancho específico, nunca o tema repetido),
  "ganchos": [{{"gancho": str (a primeira frase do post, até 90 caracteres, que faz a pessoa parar de rolar:
               número, contraste, erro comum, mito, cena ou pergunta; nada de clichê nem promessa),
               "angulo": str (o recorte específico em uma frase, que vira o assunto da peça),
               "formato": "carrossel" | "frase" | "pergunta" | "reels",
               "fonte": int (número da fonte que sustenta; 0 se for só cena do dia a dia)}}] (6 a 8, variados),
  "cuidados": [str] (o que está em disputa, desatualizado ou depende do caso)}}
"""


AMPLO = """
ASSUNTO AMPLO: o tema veio em poucas palavras (um momento do ano, data, estação ou assunto largo). Não pesquise o
tema solto: descubra onde ele encosta no ramo deste perfil ({area}) e na vida do público dele neste momento (o que muda, o que aparece mais,
o erro que as pessoas cometem, a dúvida que surge agora) e transforme isso em ganchos. Os ganchos são a parte mais
importante: concretos, de época, usáveis como primeira frase de um post hoje."""


def perfil_da_conta(nicho) -> str:
    """Quem é a conta e quem a segue, da conta do cliente (TenantConfig.voz["redacao"]): os ganchos saem do nicho
    de cada usuário, nunca de um padrão geral."""
    redacao = getattr(nicho, "redacao", None)
    if redacao is None:
        return ""
    quem = re.sub(r"^a jornalista da redação d[aeo]s?\s+", "", redacao.quem).strip()
    return f"PERFIL (os ganchos são para ele e para o público dele): {quem}. {redacao.publico}\n"


def _dominio(url: str) -> str:
    return (urlparse(url).hostname or "").removeprefix("www.")


def _concreto(texto: str) -> bool:
    return bool(re.search(r"\d|súmula|tese|art\.|artigo|lei ", texto or "", re.I))


def _lista(valor) -> list:
    return valor if isinstance(valor, list) else []


class Pesquisadora:
    def __init__(self, ia, web: BuscaWeb | None, noticias: BuscaNoticias | None = None, nicho=None,
                 hoje: date | None = None) -> None:
        from app.nicho import JURIDICO  # o padrão de sempre (Dra. Letícia)
        self._hoje = hoje
        self._ia = ia
        self._web = web
        self._noticias = noticias
        self._nicho = nicho or JURIDICO

    async def _buscar_web(self, c: Consulta) -> list[dict]:
        extra = {"include_domains": list(self._nicho.sites_oficiais or OFICIAIS)} if c.oficial else {}
        brutos = await self._web.search(c.texto, max_results=6, **extra)
        return [{"titulo": r.get("title", ""), "url": r.get("url", ""), "trecho": (r.get("content") or "")[:1000],
                 "data": ""} for r in brutos]

    async def _buscar_noticias(self, tema: str) -> list[dict]:
        achadas = await self._noticias.buscar(tema, 180)
        return [{"titulo": n.titulo, "url": n.url, "trecho": n.trecho, "veiculo": n.fonte,
                 "data": n.publicado_em.strftime("%d/%m/%Y") if n.publicado_em else ""} for n in achadas[:5]]

    async def _coletar(self, tema: str, area: str) -> tuple[list[dict], list[str]]:
        tarefas, nomes = [], []
        if self._web is not None:
            buscas = self._nicho.consultas_pesquisa(tema, area)
            if assunto_amplo(tema):  # o lado do ramo no assunto largo ("início do verão" + o que o setor discute)
                buscas.append((f"{tema} {self._nicho.consulta_padrao}", False))
            for texto, oficial in buscas:
                c = Consulta(texto, oficial)
                tarefas.append(self._buscar_web(c))
                nomes.append("web")
        if self._noticias is not None:
            tarefas.append(self._buscar_noticias(tema))
            nomes.append("notícias")
        resultados = await asyncio.gather(*tarefas, return_exceptions=True)
        fontes, falhas = [], []
        for nome, r in zip(nomes, resultados):
            if isinstance(r, BaseException):
                falhas.append(f"{nome}: {str(r)[:60]}")
            else:
                fontes += r
        vistos, unicas = set(), []
        for f in fontes:
            if f["url"] and f["url"] not in vistos:
                vistos.add(f["url"])
                unicas.append({**f, "oficial": bool(_OFICIAL.search(_dominio(f["url"])))})
        unicas.sort(key=lambda f: not f["oficial"])  # estável: oficiais primeiro, o resto na ordem da busca
        return unicas[:MAX_FONTES], falhas

    async def pesquisar(self, tema: str, area: str) -> dict:
        fontes, falhas = await self._coletar(tema, area)
        amplo = assunto_amplo(tema)
        texto_fontes = "\n\n".join(
            f"[{i + 1}]{' [OFICIAL]' if f['oficial'] else ''} {f['titulo']} ({f['url']}){' · ' + f['data'] if f['data'] else ''}"
            f"\n{f['trecho']}" for i, f in enumerate(fontes)) or "(nenhuma fonte encontrada; use só o que tiver certeza)"
        bruto = await self._ia.generate_json(PROMPT.format(
            area=area, tema=tema, fontes=texto_fontes, pesquisadora=self._nicho.pesquisadora,
            proibido=self._nicho.proibido_generico, hoje=(self._hoje or date.today()).strftime("%d/%m/%Y"),
            amplo=AMPLO.format(area=area) if amplo else "", perfil=perfil_da_conta(self._nicho)))

        def link(n) -> str:
            return fontes[n - 1]["url"] if isinstance(n, int) and 0 < n <= len(fontes) else ""

        fatos = [{"fato": str(f.get("fato", "")).strip(), "url": link(f.get("fonte"))}
                 for f in _lista(bruto.get("fatos")) if isinstance(f, dict) and f.get("fato")]
        juris = [{"referencia": str(j.get("referencia", "")), "o_que_decide": str(j.get("o_que_decide", "")),
                  "url": link(j.get("fonte"))} for j in _lista(bruto.get("jurisprudencia")) if isinstance(j, dict)]
        r = {
            "tema": tema,
            "resumo": str(bruto.get("resumo") or ""),
            "fatos": fatos,
            "base_legal": [b for b in _lista(bruto.get("base_legal")) if isinstance(b, dict)],
            "jurisprudencia": juris,
            "novidades": [str(x) for x in _lista(bruto.get("novidades"))],
            "mitos": [m for m in _lista(bruto.get("mitos")) if isinstance(m, dict)],
            "situacoes": [str(x) for x in _lista(bruto.get("situacoes"))],
            "perguntas": [str(x) for x in _lista(bruto.get("perguntas"))],
            "pontos": [str(x) for x in _lista(bruto.get("pontos"))],
            "cuidados": [str(x) for x in _lista(bruto.get("cuidados"))],
            "ganchos": [{"gancho": str(g["gancho"]).strip(), "angulo": str(g.get("angulo") or "").strip(),
                         "formato": str(g.get("formato") or ""), "url": link(g.get("fonte"))}
                        for g in _lista(bruto.get("ganchos")) if isinstance(g, dict) and str(g.get("gancho") or "").strip()],
            "amplo": amplo,
            "fontes": fontes,
        }
        r["profundidade"] = self._profundidade(r)
        r["aviso"] = self._aviso(r, falhas)
        return r

    @staticmethod
    def _profundidade(r: dict) -> dict:
        concretos = sum(_concreto(f["fato"]) and bool(f["url"]) for f in r["fatos"])
        oficiais = sum(f["oficial"] for f in r["fontes"])
        rasa = concretos < 3 or not r["fontes"]
        return {"nivel": "rasa" if rasa else "boa", "fatos_concretos": concretos, "fontes": len(r["fontes"]),
                "fontes_oficiais": oficiais}

    def _aviso(self, r: dict, falhas: list[str]) -> str:
        partes = []
        if self._web is None and self._noticias is None:
            partes.append("Busca na web desligada; o resumo veio só da IA. Confira a lei.")
        elif not r["fontes"]:
            partes.append(f"A busca na web falhou ({'; '.join(falhas)[:120]}); o resumo veio só da IA. Confira a lei.")
        elif falhas:
            partes.append(f"Parte da busca falhou ({'; '.join(falhas)[:120]}).")
        if r["amplo"] and r["ganchos"]:
            partes.append("Assunto amplo: escolha um dos ganchos abaixo para a peça sair específica.")
        elif r["profundidade"]["nivel"] == "rasa":
            sugestoes = (r["perguntas"] + r["pontos"])[:2]
            partes.append("Pesquisa rasa: poucos fatos concretos com fonte. Tente um assunto mais específico"
                          + (f", por exemplo: {' / '.join(sugestoes)}" if sugestoes else "") + ".")
        return " ".join(partes)
