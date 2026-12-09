"""Busca de fotos em vários bancos ao mesmo tempo, sem repetir imagem já usada.

Interface: `BancoDeFotos(fontes).buscar(consulta, quantidade, evitar=())` → `list[FotoBanco]`
- intercala as fontes (uma de cada) para a escolha não ficar presa a um banco só;
- pula fotos cuja URL ou página esteja em `evitar` (regra: nunca repetir imagem entre posts) e duplicadas entre bancos;
- ordena pela relevância: fotos cuja descrição tem palavras da consulta vêm primeiro; descrição com texto, logo,
  ilustração ou 3D cai para o fim; sem descrição que bata, só entram se faltarem fotos (09/12/2026);
- uma fonte fora do ar não derruba as outras; se todas falharem, levanta `RuntimeError`.

`criar_banco_de_fotos(pexels=None, pixabay=None)` monta com o que tiver chave; o Openverse entra sempre.
"""
import asyncio
import re
from itertools import zip_longest
from typing import Iterable, Protocol

from app.integrations.imagens.pexels import FotoBanco


_VAZIAS = {"the", "and", "with", "for", "of", "in", "on", "a", "an", "at", "to"}
_RUINS = re.compile(r"\b(logo|text|sign|signage|illustration|vector|cartoon|3d|render|clipart|icon|mockup|"
                    r"screenshot|banner|poster|meme)\b", re.IGNORECASE)


def relevancia(consulta: str, descricao: str) -> int:
    """Quantas palavras da consulta aparecem na descrição (raiz de 4 letras, "pharmacist" acha "pharmacy");
    -1 se a descrição indica texto, logo ou ilustração."""
    if _RUINS.search(descricao or ""):
        return -1
    desc = (descricao or "").lower()
    palavras = {w for w in re.findall(r"[a-zà-ú]+", consulta.lower()) if w not in _VAZIAS and len(w) > 2}
    return sum(1 for w in palavras if w[:4] in desc)


class FonteDeFotos(Protocol):
    async def buscar(self, consulta: str, quantidade: int = 15, orientacao: str = "portrait") -> list[FotoBanco]: ...


class BancoDeFotos:
    def __init__(self, fontes: list[FonteDeFotos]) -> None:
        self._fontes = fontes

    async def buscar(self, consulta: str, quantidade: int = 15, evitar: Iterable[str] = (),
                     orientacao: str = "portrait") -> list[FotoBanco]:
        resultados = await asyncio.gather(*(f.buscar(consulta, quantidade, orientacao) for f in self._fontes),
                                          return_exceptions=True)
        listas = [r for r in resultados if not isinstance(r, BaseException)]
        if self._fontes and not listas:
            raise RuntimeError(f"nenhum banco de fotos respondeu para '{consulta}'")
        bloqueadas = set(evitar)
        fotos: list[FotoBanco] = []
        for rodada in zip_longest(*listas):
            for foto in rodada:
                if foto is None or foto.url in bloqueadas or (foto.pagina and foto.pagina in bloqueadas):
                    continue
                bloqueadas.update({foto.url, foto.pagina} - {""})
                fotos.append(foto)
        # sorted é estável: entre fotos de mesma nota, segue a intercalação dos bancos
        notas = {id(f): relevancia(consulta, f.descricao) for f in fotos}
        boas = sorted((f for f in fotos if notas[id(f)] > 0), key=lambda f: -notas[id(f)])
        resto = [f for f in fotos if notas[id(f)] == 0] + [f for f in fotos if notas[id(f)] < 0]
        return (boas + resto)[:quantidade]


def criar_banco_de_fotos(pexels: str | None = None, pixabay: str | None = None) -> BancoDeFotos:
    from app.integrations.imagens.outros_bancos import Openverse, Pixabay
    from app.integrations.imagens.pexels import Pexels

    fontes: list[FonteDeFotos] = []
    if pexels:
        fontes.append(Pexels(pexels))
    if pixabay:
        fontes.append(Pixabay(pixabay))
    fontes.append(Openverse())
    return BancoDeFotos(fontes)
