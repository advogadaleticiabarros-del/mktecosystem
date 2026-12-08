"""Seam das fontes de notícia do Jornalista: cada adapter busca uma consulta e
devolve `Noticia`s (título, link, veículo, data, trecho). Duas fontes
independentes (Google Notícias e Tavily) permitem contar quantos veículos
diferentes deram o mesmo fato."""
import asyncio
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol


@dataclass(frozen=True)
class Noticia:
    titulo: str
    url: str
    fonte: str
    trecho: str
    publicado_em: datetime | None
    site: str = ""  # endereço do veículo (o link do Google Notícias é um redirecionamento)


class Buscador(Protocol):
    async def buscar(self, consulta: str, dias: int) -> list[Noticia]: ...


class BuscadorMultiplo:
    """Junta várias fontes ao mesmo tempo; uma fonte fora do ar ou lenta não derruba nem segura as outras.

    Desde 08/12/2026 as fontes rodam em paralelo e cada uma tem `prazo` segundos: em fila, o pedido de pauta
    passava do limite de 60 s do nginx e a tela dizia que o Jornalista não terminou a apuração."""

    def __init__(self, buscadores: list[Buscador], prazo: float = 35) -> None:
        self._buscadores = buscadores
        self._prazo = prazo

    async def buscar(self, consulta: str, dias: int) -> list[Noticia]:
        resultados = await asyncio.gather(
            *(asyncio.wait_for(b.buscar(consulta, dias), self._prazo) for b in self._buscadores),
            return_exceptions=True,
        )
        noticias: list[Noticia] = []
        erros = 0
        for r in resultados:
            if isinstance(r, BaseException):
                erros += 1
            else:
                noticias += r
        if erros == len(self._buscadores):
            raise RuntimeError(f"nenhuma fonte respondeu para '{consulta}'")
        return noticias
