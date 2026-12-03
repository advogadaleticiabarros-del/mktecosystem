"""Transforma uma peça aprovada nas imagens e na legenda que vão pro Instagram.

Interface: `montar_midia(piece, ...)` devolve `Midia(imagens, legenda,
primeiro_comentario)` — uma URL pública por imagem já renderizada em `pasta`, e o
comentário que o próprio perfil publica logo depois do post ("" = nenhum). Uma
imagem = post único; várias = carrossel. Quem publica não precisa saber o formato da peça. Se a
peça já traz arte pronta (`imagem` / `imagens` no corpo), ela é usada como está.

`publicavel(tipo)` diz se o tipo vai para o feed do Instagram: imagem própria, ou
Reels com vídeo já pronto em `corpo.video` (Midia.video). Legenda, stories, artigo e
jornal não passam por aqui.
"""
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from app.models.content_piece import ContentPiece
from app.services import render_criativo


class PecaSemConteudo(ValueError):
    """A peça não tem o texto que vira imagem (ex.: frase vazia)."""


@dataclass(frozen=True)
class Midia:
    imagens: list[str]
    legenda: str
    primeiro_comentario: str = ""
    video: str | None = None
    capa_ms: int | None = None  # Reels: quadro da capa (o do gancho)
    capa_url: str | None = None  # Reels: imagem própria de capa (corpo.capa); se houver, vale no lugar do quadro
    trial: bool = False  # Reels: Trial Reels (primeiro para quem não segue)
    trial_graduacao: str = "SS_PERFORMANCE"  # ou "MANUAL": o teste não vira post dos seguidores sozinho
    story: bool = False  # sequência de stories: cada imagem vira um story, sem legenda


CAPA_PADRAO_MS = 1200  # o texto do gancho já assentou na tela nesse quadro (motor de Reels)


class Renderizador(Protocol):
    async def slide(self, texto: str, indice: int, total: int, identidade_visual: dict, caminho_saida: str) -> None: ...
    async def frase(self, texto: str, identidade_visual: dict, caminho_saida: str) -> None: ...
    async def pergunta(self, texto: str, identidade_visual: dict, caminho_saida: str) -> None: ...


class RenderizadorPlaywright:
    async def slide(self, texto, indice, total, identidade_visual, caminho_saida):
        await render_criativo.renderizar_slide(texto, indice, total, identidade_visual, caminho_saida)

    async def frase(self, texto, identidade_visual, caminho_saida):
        await render_criativo.renderizar_frase_impacto(texto, identidade_visual, caminho_saida)

    async def pergunta(self, texto, identidade_visual, caminho_saida):
        await render_criativo.renderizar_pergunta(texto, identidade_visual, caminho_saida)


# tipo da peça → (método do renderizador, campo do corpo com o texto da imagem)
_IMAGEM_UNICA = {
    "frase": ("frase", "frase"),
    "pergunta": ("pergunta", "pergunta"),
    "estatico": ("frase", "texto_overlay"),
}


def publicavel(tipo: str) -> bool:
    return tipo in ("carrossel", "reels") or tipo in _IMAGEM_UNICA


def _legenda(corpo: dict) -> str:
    partes = [corpo.get("legenda", "").strip(), corpo.get("cta", "").strip()]
    return "\n\n".join(p for p in partes if p)


def _midia(imagens: list[str], corpo: dict) -> Midia:
    return Midia(
        imagens=imagens,
        legenda=_legenda(corpo),
        primeiro_comentario=(corpo.get("primeiro_comentario") or "").strip(),
    )


async def montar_midia(
    piece: ContentPiece,
    *,
    identidade_visual: dict,
    pasta: Path,
    base_url: str,
    prefixo: str,
    renderizador: Renderizador | None = None,
) -> Midia:
    render = renderizador or RenderizadorPlaywright()
    corpo = piece.corpo or {}
    pasta.mkdir(parents=True, exist_ok=True)

    def caminho(i: int) -> tuple[str, str]:
        nome = f"{prefixo}-{i}.png"
        return str(pasta / nome), f"{base_url}/{nome}"

    # Peça importada de outro projeto (services/importacao.py): a arte já vem pronta e é publicada como está, em
    # qualquer formato; nada é desenhado de novo (o desenho do Orbit é o de outro cliente).
    if corpo.get("importado") and piece.tipo != "reels":
        imagens = [u for u in (corpo.get("imagens") or []) if u]
        if not imagens:
            raise PecaSemConteudo("peça importada sem imagem")
        if piece.tipo == "stories":
            return Midia(imagens=imagens, legenda="", story=True)
        return _midia(imagens, corpo)

    if piece.tipo == "reels":
        if not corpo.get("video"):
            raise PecaSemConteudo("reels sem vídeo pronto")
        return Midia(imagens=[], legenda=_legenda(corpo), video=corpo["video"],
                     primeiro_comentario=(corpo.get("primeiro_comentario") or "").strip(),
                     capa_ms=int(corpo.get("capa_ms") or CAPA_PADRAO_MS), capa_url=corpo.get("capa") or (corpo.get("imagem_capa") if corpo.get("importado") else None) or None,
                     trial=bool(corpo.get("trial_reels")),
                     trial_graduacao=corpo.get("trial_graduacao") or "SS_PERFORMANCE")

    # Arte já enviada à mão (POST /media/upload) tem prioridade sobre a gerada.
    if piece.tipo == "carrossel" and corpo.get("imagens"):
        return _midia(list(corpo["imagens"]), corpo)
    if piece.tipo in _IMAGEM_UNICA and corpo.get("imagem"):
        return _midia([corpo["imagem"]], corpo)

    if piece.tipo == "carrossel":
        slides = [s for s in corpo.get("slides", []) if s]
        if not slides:
            raise PecaSemConteudo("carrossel sem slides")
        urls = []
        for i, texto in enumerate(slides):
            local, url = caminho(i)
            await render.slide(texto, i, len(slides), identidade_visual, local)
            urls.append(url)
        return _midia(urls, corpo)

    if piece.tipo not in _IMAGEM_UNICA:
        raise PecaSemConteudo(f"tipo '{piece.tipo}' não tem imagem para o Instagram")

    metodo, campo = _IMAGEM_UNICA[piece.tipo]
    texto = (corpo.get(campo) or "").strip()
    if not texto:
        raise PecaSemConteudo(f"{piece.tipo} sem '{campo}'")
    local, url = caminho(0)
    await getattr(render, metodo)(texto, identidade_visual, local)
    return _midia([url], corpo)
