import io
import json

import httpx
import pytest
from PIL import Image as PIL

from orbit_mcp import servidor
from orbit_mcp.cliente import ErroOrbit, OrbitCliente, ler_credenciais


def jpg() -> bytes:
    b = io.BytesIO()
    PIL.new("RGB", (1080, 1440), "white").save(b, "JPEG")
    return b.getvalue()


class Api:
    """API falsa do Orbit: registra pedidos e responde como a real."""

    def __init__(self, token_valido="t2") -> None:
        self.pedidos: list[tuple[str, str, dict | None]] = []
        self.token_valido = token_valido
        self.logins = 0

    def __call__(self, req: httpx.Request) -> httpx.Response:
        try:
            corpo = json.loads(req.content) if req.content else None
        except ValueError:
            corpo = {"multipart": len(req.content)}
        self.pedidos.append((req.method, req.url.path, corpo))
        if req.url.path == "/auth/login":
            self.logins += 1
            ok = corpo == {"email": "j@x.com", "password": "s"}
            return httpx.Response(200 if ok else 401, json={"access_token": self.token_valido} if ok else {})
        if req.url.path.endswith(".jpg"):
            return httpx.Response(200, content=jpg())
        if req.headers.get("Authorization") != f"Bearer {self.token_valido}":
            return httpx.Response(401, json={"detail": "token"})
        if req.url.path.endswith("/redesenhar"):
            return httpx.Response(200, json={"id": "p1", "status": "rascunho", "corpo": {"estilo": "verbete",
                                  "textos": corpo.get("textos", {}), "imagem": "https://api/media/b.jpg", "avisos": []}})
        if req.url.path == "/criacao/montar":
            if corpo["estilo"] == "x":
                return httpx.Response(422, json={"detail": "estilo desconhecido: x"})
            paginas = [f"https://api/media/c-0{i}.jpg" for i in range(1, 8)] if corpo["estilo"] == "car_v5" else []
            return httpx.Response(201, json={"id": "p1", "status": "rascunho", "tipo": "carrossel" if paginas else
                                             "estatico", "corpo": {
                "estilo": corpo["estilo"], "textos": corpo["textos"], "imagem": "https://api/media/a.jpg",
                **({"imagens": paginas} if paginas else {}),
                "avisos": [{"nivel": "atencao", "motivo": "Termo: longo"}]}})
        if req.url.path.startswith("/roteiros/"):
            if req.method == "DELETE":
                return httpx.Response(204)
            return httpx.Response(200, json={"codigo": req.url.path.rsplit("/", 1)[1], "status": "rascunho", **corpo})
        if req.url.path == "/roteiros":
            return httpx.Response(200, json=[{"codigo": "r1", "params": dict(req.url.params)}])
        if req.url.path.startswith(("/inspiracoes/", "/sons/")):
            if req.method == "DELETE" or req.url.path.endswith(("/previa", "/audio")):
                return httpx.Response(204)
            return httpx.Response(200, json={"tem_previa": False, "tem_audio": False, **corpo})
        if req.url.path == "/criacao":
            return httpx.Response(200, json=[{"id": "p1", "status": "rascunho", "corpo": {
                "estilo": "verbete", "imagem": "https://api/media/a.jpg", "texto_overlay": "Justa causa",
                "avisos": [{"nivel": "bloqueia", "motivo": "Promessa de resultado é proibida."}]}}])
        return httpx.Response(200, json={"ok": True})


def cli(api: Api, token="") -> OrbitCliente:
    return OrbitCliente("https://api", "j@x.com", "s", token, transport=httpx.MockTransport(api))


@pytest.mark.anyio
async def test_entra_sozinho_e_renova_token_vencido():
    api = Api()
    c = cli(api, token="vencido")
    assert await c.guia() == {"ok": True}
    assert api.logins == 1
    assert [p[1] for p in api.pedidos] == ["/criacao/guia", "/auth/login", "/criacao/guia"]


@pytest.mark.anyio
async def test_sem_credenciais_explica_o_que_preencher():
    c = OrbitCliente("https://api", transport=httpx.MockTransport(Api()))
    with pytest.raises(ErroOrbit, match="mcp.env"):
        await c.guia()


@pytest.mark.anyio
async def test_erro_da_api_vem_em_portugues():
    c = cli(Api())
    with pytest.raises(ErroOrbit, match="422: estilo desconhecido"):
        await c.montar({"estilo": "x", "textos": {}})


@pytest.mark.anyio
async def test_criar_peca_marca_o_autor_e_devolve_a_arte(monkeypatch):
    api = Api()
    monkeypatch.setattr(servidor, "_cliente", cli(api))
    saida = await servidor.orbit_criar_peca(tema="Atraso", estilo="verbete", textos={"termo": "Justa causa"},
                                            legenda="L", primeiro_comentario="C", alt="A")
    enviado = next(p[2] for p in api.pedidos if p[1] == "/criacao/montar")
    assert enviado["autor"] == "claude-mcp" and enviado["textos"] == {"termo": "Justa causa"}
    assert "Peça p1" in saida[0] and "[atencao] Termo: longo" in saida[0]
    assert isinstance(saida[1], servidor.Image)


@pytest.mark.anyio
async def test_aprovar_respeita_bloqueio(monkeypatch):
    api = Api()
    monkeypatch.setattr(servidor, "_cliente", cli(api))
    resposta = await servidor.orbit_aprovar_peca("p1")
    assert resposta.startswith("Não aprovei")
    assert not any(p[0] == "PATCH" for p in api.pedidos)


@pytest.mark.anyio
async def test_ajustar_junta_legenda_nos_textos(monkeypatch):
    api = Api()
    monkeypatch.setattr(servidor, "_cliente", cli(api))
    await servidor.orbit_ajustar_peca("p1", foco="50% 15%", legenda="Nova")
    enviado = next(p[2] for p in api.pedidos if p[1] == "/criacao/p1/redesenhar")
    assert enviado == {"textos": {"legenda": "Nova"}, "foco": "50% 15%"}


@pytest.mark.anyio
async def test_carrossel_manda_fotos_do_miolo_e_mostra_todas_as_paginas(monkeypatch):
    api = Api()
    monkeypatch.setattr(servidor, "_cliente", cli(api))
    saida = await servidor.orbit_criar_peca(tema="Férias", estilo="car_v5", textos={"capa_titulo": "Férias"},
                                            legenda="L", primeiro_comentario="C", alt="A",
                                            foto_url="https://f/capa.jpg", fotos_miolo=["https://f/m1.jpg"])
    enviado = next(p[2] for p in api.pedidos if p[1] == "/criacao/montar")
    assert enviado["fotos_extras"] == ["https://f/m1.jpg"]
    assert "7 páginas" in saida[0] and "c-07.jpg" in saida[0]
    prancha = PIL.open(io.BytesIO(saida[1].data))
    assert prancha.width > prancha.height  # as 7 páginas lado a lado numa imagem só
    assert sum(p[1].endswith(".jpg") for p in api.pedidos) == 7


def test_credenciais_do_arquivo_e_ambiente(tmp_path, monkeypatch):
    arq = tmp_path / "mcp.env"
    arq.write_text('# login\nORBIT_EMAIL=j@x.com\nORBIT_SENHA="s=1"\n', encoding="utf-8")
    monkeypatch.setenv("ORBIT_API", "https://outra")
    monkeypatch.delenv("ORBIT_EMAIL", raising=False)
    assert ler_credenciais(arq) == {"ORBIT_EMAIL": "j@x.com", "ORBIT_SENHA": "s=1", "ORBIT_API": "https://outra"}


@pytest.mark.anyio
async def test_ferramentas_registradas():
    nomes = {t.name for t in await servidor.orbit.list_tools()}
    assert nomes == {"orbit_guia", "orbit_pesquisar", "orbit_buscar_fotos", "orbit_criar_peca", "orbit_ajustar_peca",
                     "orbit_listar_pecas", "orbit_ver_peca", "orbit_aprovar_peca", "orbit_ver_marca",
                     "orbit_salvar_marca", "orbit_enviar_imagem", "orbit_salvar_modelo", "orbit_apagar_modelo",
                     "orbit_listar_inspiracoes", "orbit_salvar_inspiracao", "orbit_apagar_inspiracao",
                     "orbit_listar_sons", "orbit_salvar_som", "orbit_apagar_som",
                     "orbit_listar_roteiros", "orbit_salvar_roteiro", "orbit_apagar_roteiro"}


def test_cada_projeto_aponta_o_proprio_arquivo_de_login(tmp_path, monkeypatch):
    outro = tmp_path / "outro.env"
    outro.write_text("ORBIT_EMAIL=outro@x.com\nORBIT_SENHA=r\n", encoding="utf-8")
    for v in ("ORBIT_EMAIL", "ORBIT_SENHA", "ORBIT_API", "ORBIT_TOKEN"):
        monkeypatch.delenv(v, raising=False)
    monkeypatch.setenv("ORBIT_CREDENCIAIS", str(outro))
    assert ler_credenciais()["ORBIT_EMAIL"] == "outro@x.com"


@pytest.mark.anyio
async def test_salvar_marca_manda_so_as_secoes_enviadas_e_sobe_imagem(monkeypatch, tmp_path):
    api = Api()
    monkeypatch.setattr(servidor, "_cliente", cli(api))
    await servidor.orbit_salvar_marca(voz={"areas": ["Pele"]})
    assert ("PUT", "/marca", {"voz": {"areas": ["Pele"]}}) in api.pedidos
    assert "Nada para gravar" in await servidor.orbit_salvar_marca()
    logo = tmp_path / "logo.png"
    logo.write_bytes(b"png")
    await servidor.orbit_enviar_imagem(str(logo))
    assert any(p[:2] == ("POST", "/media/upload") for p in api.pedidos)
    assert "não encontrado" in await servidor.orbit_enviar_imagem(str(tmp_path / "nada.png"))


@pytest.mark.anyio
async def test_inspiracao_grava_ficha_e_previa_e_apaga(monkeypatch, tmp_path):
    api = Api()
    monkeypatch.setattr(servidor, "_cliente", cli(api))
    ficha = {"codigo": "abc", "nome": "Frase Digitada", "resumo": "Texto escrito.", "tracos": ["Cursor"]}
    assert "não encontrado" in await servidor.orbit_salvar_inspiracao(**ficha, previa_arquivo=str(tmp_path / "x.mp4"))
    assert not [p for p in api.pedidos if p[0] == "PUT"]  # arquivo errado não deixa ficha pela metade
    video = tmp_path / "v.mp4"
    video.write_bytes(b"0000ftyp")
    assert "com prévia" in await servidor.orbit_salvar_inspiracao(**ficha, previa_arquivo=str(video))
    assert [p[1] for p in api.pedidos if p[0] == "PUT"] == ["/inspiracoes/abc", "/inspiracoes/abc/previa"]
    assert "apagada" in await servidor.orbit_apagar_inspiracao("abc")


@pytest.mark.anyio
async def test_som_grava_ficha_e_audio_e_apaga(monkeypatch, tmp_path):
    api = Api()
    monkeypatch.setattr(servidor, "_cliente", cli(api))
    audio = tmp_path / "whoosh.ogg"
    audio.write_bytes(b"OggS")
    assert "com áudio" in await servidor.orbit_salvar_som("whoosh.ogg", "efeito", "Whoosh", audio_arquivo=str(audio))
    assert [p[1] for p in api.pedidos if p[0] == "PUT"] == ["/sons/whoosh.ogg", "/sons/whoosh.ogg/audio"]
    assert "apagado" in await servidor.orbit_apagar_som("whoosh.ogg")


@pytest.mark.anyio
async def test_roteiro_grava_a_ficha_inteira_lista_por_periodo_e_apaga(monkeypatch):
    api = Api()
    monkeypatch.setattr(servidor, "_cliente", cli(api))
    ficha = {"data": "2027-01-02", "hora": "19:00", "serie": "mito-ou-lei", "titulo": "Gritar", "gancho": "Grita?",
             "cenas": [{"tempo": "0-3s", "tela": "Roleta", "fala": "Mito ou lei?"}], "legenda": "Texto #clt"}
    assert "2027-01-02-gritar" in await servidor.orbit_salvar_roteiro("2027-01-02-gritar", **ficha)
    metodo, caminho, corpo = [p for p in api.pedidos if p[0] == "PUT"][0]
    assert caminho == "/roteiros/2027-01-02-gritar"
    assert corpo["cenas"] == ficha["cenas"] and corpo["quem_grava"] == "motor" and corpo["veredito"] == ""
    assert '"de": "2027-01-01"' in await servidor.orbit_listar_roteiros(de="2027-01-01")
    assert "apagado" in await servidor.orbit_apagar_roteiro("2027-01-02-gritar")
