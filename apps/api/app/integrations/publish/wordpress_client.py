"""Publica um artigo num blog WordPress que tem o plugin do cliente com a rota `POST /wp-json/psb/v1/artigos`
(plugin "ProSystem Blog" 1.4.0+). O plugin grava os mesmos campos do visual que o importador do projeto, então o
post sai com o design do blog que já está no ar.

`credencial` = "<usuário> <senha de aplicativo>" (a senha do WordPress vem em blocos separados por espaço).
"""
import httpx


class FalhaWordPress(RuntimeError):
    """O WordPress recusou ou não respondeu; a mensagem diz o motivo."""


def separar_credencial(credencial: str) -> tuple[str, str]:
    partes = credencial.strip().split(None, 1)
    if len(partes) != 2:
        raise ValueError("Cole o usuário do WordPress e a senha de aplicativo, separados por espaço.")
    return partes[0], partes[1]


async def publicar_no_wordpress(site: str, credencial: str, artigo: dict, *,
                                transport: httpx.AsyncBaseTransport | None = None) -> str:
    """Devolve o link público do post."""
    usuario, senha = separar_credencial(credencial)
    async with httpx.AsyncClient(transport=transport, timeout=120) as client:
        resposta = await client.post(f"{site.rstrip('/')}/wp-json/psb/v1/artigos", json=artigo, auth=(usuario, senha))
    if resposta.status_code >= 300:
        raise FalhaWordPress(f"WordPress respondeu {resposta.status_code}: {resposta.text[:300]}")
    link = (resposta.json() or {}).get("link")
    if not link:
        raise FalhaWordPress("WordPress não devolveu o link do post.")
    return link
