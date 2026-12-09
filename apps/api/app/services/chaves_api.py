"""Chaves de API de serviços externos, cadastradas pela tela de Configurações.

Interface:
- `salvar_chave(db, tenant_id, provedor, chave)` — testa a chave no próprio
  serviço e só então guarda criptografada (Fernet, a mesma do token do
  Instagram). Chave recusada levanta `ChaveRecusada` e nada é salvo.
- `status_chaves(db, tenant_id)` — o que a tela pode mostrar: configurada,
  4 últimos caracteres, quando foi validada. Nunca o valor.
- `obter_chave(db, tenant_id, provedor)` — valor em claro para uso interno;
  sem cadastro, cai na variável de ambiente (ex.: OPENAI_API_KEY).
- `remover_chave(db, tenant_id, provedor)`.
"""
import re
import uuid
from datetime import datetime, timezone

import httpx
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.crypto import decrypt_token, encrypt_token
from app.models.chave_api import ChaveApi


class ChaveRecusada(ValueError):
    """O serviço disse que a chave não vale."""


async def validar_openai(chave: str, transport: httpx.AsyncBaseTransport | None = None) -> None:
    async with httpx.AsyncClient(transport=transport, timeout=20) as client:
        resposta = await client.get("https://api.openai.com/v1/models", headers={"Authorization": f"Bearer {chave}"})
    if resposta.status_code in (401, 403):
        raise ChaveRecusada(
            "A OpenAI recusou essa chave. Confira se copiou a chave inteira e se ela está ativa no painel da OpenAI."
        )
    resposta.raise_for_status()


async def validar_pexels(chave: str, transport: httpx.AsyncBaseTransport | None = None) -> None:
    async with httpx.AsyncClient(transport=transport, timeout=20) as client:
        resposta = await client.get("https://api.pexels.com/v1/search", params={"query": "office", "per_page": 1},
                                    headers={"Authorization": chave})
    if resposta.status_code in (401, 403):
        raise ChaveRecusada("O Pexels recusou essa chave. Confira se copiou a chave inteira em pexels.com/api.")
    resposta.raise_for_status()


def separar_tiktok(chave: str) -> tuple[str, str]:
    """A TikTok entrega duas credenciais (Client Key e Client Secret); no painel elas vêm juntas, separadas por
    espaço, quebra de linha ou dois-pontos."""
    partes = chave.replace(":", " ").split()
    if len(partes) != 2:
        raise ChaveRecusada("Cole a Client Key e o Client Secret do app da TikTok, um depois do outro, separados por espaço.")
    return partes[0], partes[1]


async def validar_tiktok(chave: str, transport: httpx.AsyncBaseTransport | None = None) -> None:
    client_key, client_secret = separar_tiktok(chave)
    async with httpx.AsyncClient(transport=transport, timeout=20) as client:
        resposta = await client.post("https://open.tiktokapis.com/v2/oauth/token/", data={
            "client_key": client_key, "client_secret": client_secret, "grant_type": "client_credentials"})
    corpo = resposta.json() if resposta.content else {}
    if resposta.status_code in (400, 401, 403) or corpo.get("error") or not corpo.get("access_token"):
        raise ChaveRecusada("A TikTok recusou essas credenciais. Confira a Client Key e o Client Secret na aba do app "
                            "(Sandbox ou Production) em developers.tiktok.com.")
    resposta.raise_for_status()


async def validar_bing(chave: str, transport: httpx.AsyncBaseTransport | None = None) -> None:
    from app.services.site_descoberta import BING_API, SITE

    async with httpx.AsyncClient(transport=transport, timeout=20) as client:
        resposta = await client.get(f"{BING_API}/GetUrlSubmissionQuota", params={"siteUrl": SITE, "apikey": chave})
    if 400 <= resposta.status_code < 500:
        raise ChaveRecusada("O Bing recusou essa chave. Confira se o site já está no Bing Webmaster Tools e se copiou "
                            "a chave inteira (Configurações → Acesso à API).")
    resposta.raise_for_status()


def separar_linkedin(chave: str) -> tuple[str, str]:
    """"<Client ID> <Client Secret>". O Client ID do LinkedIn é só letras minúsculas e números (ex.: 77ke7bdixbp3dw);
    um link colado por engano (como o endereço de retorno) é recusado aqui, antes de chegar ao LinkedIn."""
    if "http" in chave.lower() or "/" in chave:
        raise ChaveRecusada("Isso parece um link. Aqui vão o Client ID e o Client Secret, que ficam na aba \"Auth\" "
                            "do aplicativo, em \"Application credentials\". O endereço de retorno vai no LinkedIn, "
                            "não no Orbit.")
    partes = chave.split()
    if len(partes) != 2:
        raise ChaveRecusada("Cole o Client ID e o Client Secret do aplicativo do LinkedIn, um depois do outro, "
                            "separados por espaço.")
    client_id, client_secret = partes
    if not re.fullmatch(r"[a-z0-9]{8,30}", client_id):
        raise ChaveRecusada("O primeiro valor não parece um Client ID do LinkedIn (só letras minúsculas e números, "
                            "como 77ke7bdixbp3dw). Confira a ordem: primeiro o Client ID, depois o Client Secret.")
    if len(client_secret) < 10:
        raise ChaveRecusada("O Client Secret parece incompleto. Clique no olho ao lado dele na aba \"Auth\" e copie "
                            "o valor inteiro.")
    return client_id, client_secret


async def validar_linkedin(chave: str, transport: httpx.AsyncBaseTransport | None = None) -> None:
    from app.integrations.social.linkedin_api import credenciais_validas

    client_id, client_secret = separar_linkedin(chave)
    if not await credenciais_validas(client_id, client_secret, transport=transport):
        raise ChaveRecusada("O LinkedIn recusou essas chaves. Confira o Client ID e o Client Secret na aba "
                            "\"Auth\" do aplicativo em linkedin.com/developers/apps.")


def _validador_http(metodo: str, url: str, montar, recusado: set[int], mensagem: str):
    """Valida uma chave fazendo uma chamada barata no próprio serviço. `montar(chave)` devolve os kwargs do pedido."""

    async def validar(chave: str, transport: httpx.AsyncBaseTransport | None = None) -> None:
        async with httpx.AsyncClient(transport=transport, timeout=30) as client:
            resposta = await client.request(metodo, url, **montar(chave))
        if resposta.status_code in recusado:
            raise ChaveRecusada(mensagem)
        resposta.raise_for_status()

    return validar


validar_pixabay = _validador_http(
    "GET", "https://pixabay.com/api/", lambda k: {"params": {"key": k, "q": "office", "per_page": 3}}, {400, 401, 403},
    "O Pixabay recusou essa chave. Ela fica em pixabay.com/api/docs, logada, no campo \"key\".")
validar_newsdata = _validador_http(
    "GET", "https://newsdata.io/api/1/latest", lambda k: {"params": {"apikey": k, "q": "trabalho", "language": "pt"}},
    {401, 403}, "O NewsData recusou essa chave. Copie de novo em newsdata.io/api-key.")
validar_google = _validador_http(
    "POST", "https://safebrowsing.googleapis.com/v4/threatMatches:find",
    lambda k: {"params": {"key": k}, "json": {
        "client": {"clientId": "orbit", "clientVersion": "1.0"},
        "threatInfo": {"threatTypes": ["MALWARE"], "platformTypes": ["ANY_PLATFORM"], "threatEntryTypes": ["URL"],
                       "threatEntries": [{"url": "https://advogadaleticiabarros.com.br"}]}}},
    {400, 401, 403},
    "O Google recusou essa chave. No Google Cloud, ative \"PageSpeed Insights API\" e \"Safe Browsing API\" no "
    "projeto da chave e confira se ela não está restrita a outro serviço.")
validar_bitly = _validador_http(
    "GET", "https://api-ssl.bitly.com/v4/user", lambda k: {"headers": {"Authorization": f"Bearer {k}"}}, {401, 403},
    "O Bitly recusou esse token. Gere um novo em Settings → Developer settings → API.")
validar_removebg = _validador_http(
    "GET", "https://api.remove.bg/v1.0/account", lambda k: {"headers": {"X-Api-Key": k}}, {401, 403},
    "O remove.bg recusou essa chave. Ela fica em remove.bg/dashboard#api-key.")


async def validar_wordpress(chave: str, transport: httpx.AsyncBaseTransport | None = None) -> None:
    """Só confere o formato: o site de cada cliente fica em canais.blog_publicacao, e a primeira publicação testa
    a senha de verdade (erro vira tentativa no calendário)."""
    from app.integrations.publish.wordpress_client import separar_credencial

    try:
        separar_credencial(chave)
    except ValueError as e:
        raise ChaveRecusada(str(e)) from None


PROVEDORES = {
    "openai": {
        "nome": "OpenAI",
        "uso": "Terceira fonte do Jornalista: pesquisa na web, inclusive sites de tribunais e do governo.",
        "variavel": "OPENAI_API_KEY",
        "validar": validar_openai,
    },
    "pexels": {
        "nome": "Pexels",
        "uso": "Banco de fotos para capas e slides: busca a imagem certa para o tema de cada post.",
        "variavel": "PEXELS_API_KEY",
        "validar": validar_pexels,
    },
    "tiktok": {
        "nome": "TikTok",
        "uso": "Publicação automática dos Reels no TikTok. Cole a Client Key e o Client Secret do app, separados por espaço.",
        "variavel": "TIKTOK_CLIENT",
        "campos": ["Client Key", "Client Secret"],
        "validar": validar_tiktok,
    },
    "linkedin": {
        "nome": "LinkedIn",
        "uso": "Publicação dos posts no perfil da Dra. O Client ID e o Client Secret ficam na aba \"Auth\" do aplicativo.",
        "variavel": "LINKEDIN_CLIENT",
        "campos": ["Client ID", "Client Secret"],
        "validar": validar_linkedin,
    },
    "bing": {
        "nome": "Bing Webmaster",
        "uso": "Avisa o Bing (que alimenta o Copilot e o ChatGPT) a cada artigo publicado ou alterado no blog.",
        "variavel": "BING_WEBMASTER_API_KEY",
        "validar": validar_bing,
    },
    "pixabay": {
        "nome": "Pixabay",
        "uso": "Segundo banco de fotos, junto com o Pexels e o Openverse: mais opções e menos foto repetida.",
        "variavel": "PIXABAY_API_KEY",
        "validar": validar_pixabay,
    },
    "newsdata": {
        "nome": "NewsData",
        "uso": "Mais uma fonte de notícias em português para o Jornalista (veículos brasileiros, últimas 48 horas).",
        "variavel": "NEWSDATA_API_KEY",
        "validar": validar_newsdata,
    },
    "google": {
        "nome": "Google (PageSpeed e Safe Browsing)",
        "uso": "Nota de velocidade e SEO do site e conferência de links perigosos antes de enviar a newsletter.",
        "variavel": "GOOGLE_API_KEY",
        "validar": validar_google,
    },
    "bitly": {
        "nome": "Bitly",
        "uso": "Link curto com contagem de cliques para bio, stories, LinkedIn e newsletter.",
        "variavel": "BITLY_TOKEN",
        "validar": validar_bitly,
    },
    "removebg": {
        "nome": "remove.bg",
        "uso": "Recorta o fundo do retrato da Dra. para as capas em quadro 3D.",
        "variavel": "REMOVEBG_API_KEY",
        "validar": validar_removebg,
    },
    "wordpress": {
        "nome": "WordPress (blog)",
        "uso": "Publicação dos artigos aprovados no blog WordPress do cliente. Cole o usuário e a senha de aplicativo.",
        "variavel": "WORDPRESS_CREDENCIAL",
        "campos": ["Usuário", "Senha de aplicativo"],
        "validar": validar_wordpress,
    },
}


def _status(provedor: str, linha: ChaveApi | None) -> dict:
    info = PROVEDORES[provedor]
    via_ambiente = linha is None and bool(getattr(settings, info["variavel"], ""))
    return {
        "provedor": provedor,
        "nome": info["nome"],
        "uso": info["uso"],
        "campos": info.get("campos"),
        "configurada": linha is not None or via_ambiente,
        "final": linha.final if linha else None,
        "validada_em": linha.validada_em.isoformat() if linha else None,
        "origem": "painel" if linha else ("servidor" if via_ambiente else None),
    }


async def _linha(db: AsyncSession, tenant_id: uuid.UUID, provedor: str) -> ChaveApi | None:
    return (
        await db.execute(select(ChaveApi).where(ChaveApi.tenant_id == tenant_id, ChaveApi.provedor == provedor))
    ).scalar_one_or_none()


async def salvar_chave(db: AsyncSession, tenant_id: uuid.UUID, provedor: str, chave: str, validar=None) -> dict:
    if provedor not in PROVEDORES:
        raise KeyError(provedor)
    chave = chave.strip()
    if len(chave) < 8:
        raise ChaveRecusada("Essa chave parece incompleta. Copie de novo a chave inteira.")
    await (validar or PROVEDORES[provedor]["validar"])(chave)

    linha = await _linha(db, tenant_id, provedor)
    if linha is None:
        linha = ChaveApi(tenant_id=tenant_id, provedor=provedor)
        db.add(linha)
    linha.chave_criptografada = encrypt_token(chave)
    linha.final = chave[-4:]
    linha.validada_em = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(linha)
    return _status(provedor, linha)


async def status_chaves(db: AsyncSession, tenant_id: uuid.UUID) -> list[dict]:
    return [_status(p, await _linha(db, tenant_id, p)) for p in PROVEDORES]


async def obter_chave(db: AsyncSession, tenant_id: uuid.UUID, provedor: str) -> str | None:
    linha = await _linha(db, tenant_id, provedor)
    if linha is not None:
        return decrypt_token(linha.chave_criptografada)
    return getattr(settings, PROVEDORES[provedor]["variavel"], "") or None


async def remover_chave(db: AsyncSession, tenant_id: uuid.UUID, provedor: str) -> None:
    await db.execute(delete(ChaveApi).where(ChaveApi.tenant_id == tenant_id, ChaveApi.provedor == provedor))
    await db.commit()
