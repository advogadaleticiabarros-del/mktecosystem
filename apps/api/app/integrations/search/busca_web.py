"""Busca na web do Orbit: Tavily primeiro e, se ele falhar, a pesquisa web da OpenAI no mesmo formato.

Interface (a mesma do TavilyClient):
    busca = criar_busca_web(openai_key)          # None se não houver nenhuma chave
    resultados = await busca.search(consulta, max_results=6, include_domains=[...])
    # [{"title", "url", "content"}]

Por que existe (04/12/2026): o plano gratuito do Tavily (1.000 buscas por mês) acabou e a pesquisa da Criação ficou
sem web. A reserva mantém a qualidade: a OpenAI pesquisa de verdade, e só entram páginas que ela citou (url_citation),
com o parágrafo que traz os dados daquela página. Limite do plano (432/429) ou chave recusada pausa o Tavily por
algumas horas, valendo para todas as instâncias da mesma chave, para não gastar tempo batendo na porta fechada.
"""
import logging
from datetime import datetime, timedelta, timezone
from typing import Protocol
from urllib.parse import urlparse

import httpx

logger = logging.getLogger(__name__)

URL_OPENAI = "https://api.openai.com/v1/responses"
PAUSA = timedelta(hours=6)
_STATUS_DE_PAUSA = {401, 403, 429, 432, 433}
_pausado_ate: dict[str, datetime] = {}  # chave da conta → até quando não tentar o principal

PROMPT = """\
Pesquise na web, no Brasil: {consulta}
{sites}Para cada página útil que encontrar (até {maximo}), escreva um parágrafo próprio de 2 a 4 frases só com os \
dados concretos dela (números, prazos, percentuais, requisitos, exceções, artigo de lei, data, nome de quem decidiu \
ou publicou) e termine o parágrafo citando a página. Um parágrafo por página, separados por linha em branco. Nada de \
introdução, conclusão ou opinião; ignore loja, anúncio e página sem conteúdo.
"""


class BuscaWeb(Protocol):
    async def search(self, query: str, max_results: int = 5, topic: str = "general", days: int | None = None,
                     include_domains: list[str] | None = None) -> list[dict]: ...


def _sem_rastreio(url: str) -> str:
    return url.split("?utm_")[0].split("&utm_")[0].rstrip("/")


class OpenAIBuscaWeb:
    """Responses API + web_search, devolvendo as páginas citadas no formato do Tavily."""

    def __init__(self, api_key: str, model: str, transport: httpx.AsyncBaseTransport | None = None) -> None:
        self._api_key = api_key
        self._model = model
        self._transport = transport

    async def _pedir(self, client: httpx.AsyncClient, query: str, maximo: int, sites: list[str] | None,
                     filtrar: bool) -> httpx.Response:
        ferramenta: dict = {"type": "web_search", "user_location": {"type": "approximate", "country": "BR"}}
        if sites and filtrar:
            ferramenta["filters"] = {"allowed_domains": sites}
        texto_sites = f"Use só páginas destes sites: {', '.join(sites)}.\n" if sites else ""
        return await client.post(URL_OPENAI, headers={"Authorization": f"Bearer {self._api_key}"}, json={
            "model": self._model, "tools": [ferramenta],
            "input": PROMPT.format(consulta=query, sites=texto_sites, maximo=maximo)})

    async def search(self, query: str, max_results: int = 5, topic: str = "general", days: int | None = None,
                     include_domains: list[str] | None = None) -> list[dict]:
        async with httpx.AsyncClient(transport=self._transport, timeout=180) as client:
            resposta = await self._pedir(client, query, max_results, include_domains, filtrar=True)
            if resposta.status_code == 400 and include_domains:  # modelo sem filtro de sites: pede no texto
                resposta = await self._pedir(client, query, max_results, include_domains, filtrar=False)
            resposta.raise_for_status()

        paginas: list[dict] = []
        vistas: set[str] = set()
        for item in resposta.json().get("output", []):
            if item.get("type") != "message":
                continue
            for parte in item.get("content", []):
                texto = parte.get("text", "")
                for a in parte.get("annotations", []):
                    if a.get("type") != "url_citation" or not a.get("url"):
                        continue
                    url = _sem_rastreio(a["url"])
                    if url in vistas:
                        continue
                    vistas.add(url)
                    inicio = texto.rfind("\n", 0, a.get("start_index", 0)) + 1
                    paragrafo = texto[inicio: a.get("start_index", 0)].strip(" -*•([")
                    titulo = (a.get("title") or urlparse(url).netloc.removeprefix("www.")).strip()
                    paginas.append({"title": titulo, "url": url, "content": paragrafo[:1000]})
        return paginas[:max_results]


class BuscaComReserva:
    def __init__(self, principal: BuscaWeb, reserva: BuscaWeb, chave: str = "") -> None:
        self._principal = principal
        self._reserva = reserva
        self._chave = chave

    async def search(self, query: str, max_results: int = 5, topic: str = "general", days: int | None = None,
                     include_domains: list[str] | None = None) -> list[dict]:
        args = dict(max_results=max_results, topic=topic, days=days, include_domains=include_domains)
        if datetime.now(timezone.utc) >= _pausado_ate.get(self._chave, datetime.min.replace(tzinfo=timezone.utc)):
            try:
                return await self._principal.search(query, **args)
            except Exception as exc:
                status = exc.response.status_code if isinstance(exc, httpx.HTTPStatusError) else None
                if status in _STATUS_DE_PAUSA:
                    _pausado_ate[self._chave] = datetime.now(timezone.utc) + PAUSA
                    logger.warning("Tavily recusou (%s): pausado por %s; usando a pesquisa web da OpenAI.", status, PAUSA)
                else:
                    logger.warning("Tavily falhou (%s); usando a pesquisa web da OpenAI.", str(exc)[:80])
        return await self._reserva.search(query, **args)


class BuscaNoticiasGratis:
    """Google Notícias (sem custo) no formato da busca: serve à verificação de atualidade, que procura notícia de
    mudança de lei ou decisão (04/12/2026: antes gastava Tavily)."""

    def __init__(self, noticias, dias: int = 60) -> None:
        self._noticias = noticias  # GoogleNewsRSS
        self._dias = dias

    async def search(self, query: str, max_results: int = 5, topic: str = "general", days: int | None = None,
                     include_domains: list[str] | None = None) -> list[dict]:
        achadas = await self._noticias.buscar(query, days or self._dias)
        return [{"title": n.titulo, "url": n.url,
                 "content": f"{n.fonte}{n.publicado_em.strftime(', %d/%m/%Y') if n.publicado_em else ''}: {n.trecho}"}
                for n in achadas[:max_results]]


def criar_busca_noticias() -> BuscaNoticiasGratis:
    from app.integrations.noticias.google_news import GoogleNewsRSS

    return BuscaNoticiasGratis(GoogleNewsRSS(limite=8))


def criar_busca_web(openai_key: str | None = None) -> BuscaWeb | None:
    """Tavily com a OpenAI de reserva; só uma delas se só houver uma chave; None sem nenhuma."""
    from app.config import settings
    from app.integrations.search.tavily_client import TavilyClient

    openai_key = openai_key or settings.OPENAI_API_KEY
    tavily = TavilyClient(api_key=settings.TAVILY_API_KEY) if settings.TAVILY_API_KEY else None
    reserva = OpenAIBuscaWeb(openai_key, settings.OPENAI_RADAR_MODEL) if openai_key else None
    if tavily and reserva:
        return BuscaComReserva(tavily, reserva, chave=settings.TAVILY_API_KEY[-8:])
    return tavily or reserva
