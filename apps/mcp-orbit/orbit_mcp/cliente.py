"""Cliente da API do Orbit usado pelo MCP: login, nova tentativa quando o token vence e mensagens de erro em português.

Interface: `OrbitCliente(base_url, email, senha, token)` com um método por ação da Criação
(`guia`, `pesquisar`, `fotos`, `montar`, `ajustar`, `pecas`, `aprovar`, `baixar`) e da marca
(`marca`, `salvar_marca`, `enviar_imagem`) e dos modelos de arte da conta (`salvar_modelo`, `apagar_modelo`,
`previa`) e das inspirações (`inspiracoes`, `salvar_inspiracao`, `apagar_inspiracao`) e da biblioteca de vozes e efeitos (`sons`, `salvar_som`, `apagar_som`) e dos roteiros de Reels (`roteiros`,
`salvar_roteiro`, `apagar_roteiro`).

Cada projeto do Claude entra com o login do próprio cliente (regra da Jessica, 02/12/2026: nunca misturar clientes):
`ORBIT_CREDENCIAIS` aponta o arquivo de login daquele projeto (ex.: ~/.orbit/<cliente>.env).
O transporte HTTP entra pelo construtor para testar sem rede.
"""
import os
from pathlib import Path

import httpx

API_PADRAO = "https://api.orbit.advogadaleticiabarros.com.br"
ARQUIVO_CREDENCIAIS = Path.home() / ".orbit" / "mcp.env"


class ErroOrbit(RuntimeError):
    pass


def arquivo_de_login() -> Path:
    """O arquivo de login do projeto (`ORBIT_CREDENCIAIS`); sem ele, ~/.orbit/mcp.env."""
    return Path(os.environ["ORBIT_CREDENCIAIS"]).expanduser() if os.environ.get("ORBIT_CREDENCIAIS") \
        else ARQUIVO_CREDENCIAIS


def ler_credenciais(arquivo: Path | None = None) -> dict:
    """Variáveis ORBIT_* do ambiente; o arquivo de login do projeto preenche o que faltar."""
    arquivo = arquivo or arquivo_de_login()
    valores: dict[str, str] = {}
    if arquivo.exists():
        for linha in arquivo.read_text(encoding="utf-8").splitlines():
            if "=" in linha and not linha.lstrip().startswith("#"):
                chave, valor = linha.split("=", 1)
                valores[chave.strip()] = valor.strip().strip('"')
    for chave in ("ORBIT_API", "ORBIT_EMAIL", "ORBIT_SENHA", "ORBIT_TOKEN"):
        if os.environ.get(chave):
            valores[chave] = os.environ[chave]
    return valores


class OrbitCliente:
    def __init__(self, base_url: str = API_PADRAO, email: str = "", senha: str = "", token: str = "",
                 transport: httpx.AsyncBaseTransport | None = None) -> None:
        self._base = base_url.rstrip("/")
        self._email, self._senha, self._token = email, senha, token
        self._transport = transport

    @classmethod
    def do_ambiente(cls) -> "OrbitCliente":
        c = ler_credenciais()
        return cls(c.get("ORBIT_API", API_PADRAO), c.get("ORBIT_EMAIL", ""), c.get("ORBIT_SENHA", ""),
                   c.get("ORBIT_TOKEN", ""))

    def _http(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(base_url=self._base, transport=self._transport, timeout=180,
                                 headers={"User-Agent": "orbit-mcp/1.0"})

    async def _entrar(self) -> None:
        if not (self._email and self._senha):
            raise ErroOrbit(f"Sem login do Orbit: preencha ORBIT_EMAIL e ORBIT_SENHA em {arquivo_de_login()}.")
        async with self._http() as http:
            r = await http.post("/auth/login", json={"email": self._email, "password": self._senha})
        if r.status_code != 200:
            raise ErroOrbit(f"O Orbit recusou o login: confira o e-mail e a senha em {arquivo_de_login()}.")
        self._token = r.json()["access_token"]

    async def _pedir(self, metodo: str, caminho: str, **kwargs):
        if not self._token:
            await self._entrar()
        for tentativa in range(2):
            async with self._http() as http:
                r = await http.request(metodo, caminho, headers={"Authorization": f"Bearer {self._token}"}, **kwargs)
            if r.status_code == 401 and tentativa == 0 and self._email:
                await self._entrar()  # token de 24 h vencido: entra de novo e repete
                continue
            break
        if r.status_code >= 400:
            try:
                detalhe = r.json().get("detail")
            except ValueError:
                detalhe = r.text[:200]
            raise ErroOrbit(f"O Orbit respondeu {r.status_code}: {detalhe}")
        return r.json() if r.content else None  # 204: apagar e enviar prévia não devolvem corpo

    async def guia(self) -> dict:
        return await self._pedir("GET", "/criacao/guia")

    async def pesquisar(self, tema: str, area: str) -> dict:
        return await self._pedir("POST", "/criacao/pesquisar", json={"tema": tema, "area": area})

    async def fotos(self, consulta: str, quantidade: int = 8, evitar: list[str] | None = None) -> list[dict]:
        return await self._pedir("POST", "/ferramentas/fotos",
                                 json={"consulta": consulta, "quantidade": quantidade, "evitar": evitar or []})

    async def montar(self, dados: dict) -> dict:
        return await self._pedir("POST", "/criacao/montar", json={"autor": "claude-mcp", **dados})

    async def ajustar(self, peca_id: str, mudancas: dict) -> dict:
        return await self._pedir("POST", f"/criacao/{peca_id}/redesenhar", json=mudancas)

    async def pecas(self) -> list[dict]:
        return await self._pedir("GET", "/criacao")

    async def aprovar(self, peca_id: str) -> dict:
        return await self._pedir("PATCH", f"/content/{peca_id}", json={"status": "aprovado"})

    async def marca(self) -> dict:
        return await self._pedir("GET", "/marca")

    async def salvar_marca(self, secoes: dict) -> dict:
        return await self._pedir("PUT", "/marca", json=secoes)

    async def enviar_imagem(self, caminho: str) -> dict:
        arquivo = Path(caminho).expanduser()
        if not arquivo.is_file():
            raise ErroOrbit(f"Arquivo não encontrado: {arquivo}")
        tipo = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp",
                ".svg": "image/svg+xml"}.get(arquivo.suffix.lower(), "application/octet-stream")
        return await self._pedir("POST", "/media/upload", files={"arquivo": (arquivo.name, arquivo.read_bytes(), tipo)})

    async def salvar_modelo(self, estilo_id: str, definicao: dict, html: str) -> dict:
        return await self._pedir("PUT", f"/criacao/modelos/{estilo_id}", json={"definicao": definicao, "html": html})

    async def apagar_modelo(self, estilo_id: str) -> None:
        await self._pedir("DELETE", f"/criacao/modelos/{estilo_id}")

    async def previa(self, estilo_id: str) -> dict:
        return await self._pedir("GET", f"/criacao/estilos/{estilo_id}/previa")

    async def inspiracoes(self) -> list[dict]:
        return await self._pedir("GET", "/inspiracoes")

    async def salvar_inspiracao(self, codigo: str, ficha: dict, previa: str | None = None) -> dict:
        arquivo = Path(previa).expanduser() if previa else None
        if arquivo and not arquivo.is_file():
            raise ErroOrbit(f"Arquivo não encontrado: {arquivo}")
        item = await self._pedir("PUT", f"/inspiracoes/{codigo}", json=ficha)
        if arquivo:
            await self._pedir("PUT", f"/inspiracoes/{codigo}/previa",
                              files={"arquivo": (arquivo.name, arquivo.read_bytes(), "video/mp4")})
            item["tem_previa"] = True
        return item

    async def apagar_inspiracao(self, codigo: str) -> None:
        await self._pedir("DELETE", f"/inspiracoes/{codigo}")

    async def roteiros(self, de: str | None = None, ate: str | None = None) -> list[dict]:
        params = {k: v for k, v in (("de", de), ("ate", ate)) if v}
        return await self._pedir("GET", "/roteiros", params=params)

    async def salvar_roteiro(self, codigo: str, ficha: dict) -> dict:
        return await self._pedir("PUT", f"/roteiros/{codigo}", json=ficha)

    async def apagar_roteiro(self, codigo: str) -> None:
        await self._pedir("DELETE", f"/roteiros/{codigo}")

    async def sons(self) -> list[dict]:
        return await self._pedir("GET", "/sons")

    async def salvar_som(self, codigo: str, ficha: dict, audio: str | None = None) -> dict:
        arquivo = Path(audio).expanduser() if audio else None
        if arquivo and not arquivo.is_file():
            raise ErroOrbit(f"Arquivo não encontrado: {arquivo}")
        item = await self._pedir("PUT", f"/sons/{codigo}", json=ficha)
        if arquivo:
            await self._pedir("PUT", f"/sons/{codigo}/audio", files={"arquivo": (arquivo.name, arquivo.read_bytes())})
            item["tem_audio"] = True
        return item

    async def apagar_som(self, codigo: str) -> None:
        await self._pedir("DELETE", f"/sons/{codigo}")

    async def baixar(self, url: str) -> bytes:
        async with httpx.AsyncClient(transport=self._transport, timeout=60, follow_redirects=True) as http:
            r = await http.get(url)
        r.raise_for_status()
        return r.content
