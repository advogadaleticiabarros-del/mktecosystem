"""Tavily na web aberta (não só notícias): guias, estudos, tendências e sites do setor.

Só nos pedidos sob encomenda do Jornalista (04/12/2026): assunto que não é notícia ("pacote estético para casal")
também precisa de material. Vem sem data; o selo de verificação continua por regra fixa (fonte única = conferir).
"""
from urllib.parse import urlparse

from app.integrations.noticias.base import Noticia


def _veiculo(url: str) -> str:
    return urlparse(url).netloc.lower().removeprefix("www.") or "web"


class TavilyWeb:
    def __init__(self, tavily, limite: int = 6) -> None:
        self._tavily = tavily  # TavilyClient (ou qualquer objeto com `search`)
        self._limite = limite

    async def buscar(self, consulta: str, dias: int) -> list[Noticia]:
        resultados = await self._tavily.search(consulta, max_results=self._limite, topic="general")
        return [Noticia(titulo=(r.get("title") or "").strip(), url=r.get("url", ""), fonte=_veiculo(r.get("url", "")),
                        trecho=(r.get("content") or "")[:600], publicado_em=None, site=r.get("url", ""))
                for r in resultados if (r.get("title") or "").strip() and r.get("url")]
