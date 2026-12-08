from dataclasses import dataclass
from pathlib import Path

import pytest

from app.core.security import create_access_token, hash_password
from app.criacao import estilos as cat
from app.criacao.arte import foto_leve, montar_html
from app.criacao.estudio import Estudio, conferir
from app.main import app
from app.models.content_piece import ContentPiece
from app.models.tenant import Tenant, TenantConfig
from app.models.user import User
from app.routers.criacao import get_estudio, marca_do_cliente

MARCA = {"nome": "Letícia Barros", "registro": "OAB/ES 39.948", "area": "Direito Trabalhista"}


class IAFalsa:
    def __init__(self, respostas: list[dict]) -> None:
        self.respostas = list(respostas)
        self.prompts: list[str] = []

    async def generate_json(self, prompt: str) -> dict:
        self.prompts.append(prompt)
        return self.respostas.pop(0)

    async def generate_text(self, prompt: str) -> str:
        return ""


class BuscadorFalso:
    async def search(self, query, max_results=5, topic="general", days=None, include_domains=None):
        return [{"title": "CLT art. 482", "url": "https://planalto.gov.br/clt", "content": "Justa causa..."}]


@dataclass
class Foto:
    url: str
    autor: str = "Fulana"
    pagina: str = ""
    descricao: str = ""
    fonte: str = "pexels"
    licenca: str = "Licença Pexels"


class FotosFalsas:
    async def buscar(self, consulta, quantidade=15, evitar=(), orientacao="portrait"):
        return [Foto(f"https://images.pexels.com/{consulta.replace(' ', '-')}-{i}.jpg") for i in range(3)
                if f"https://images.pexels.com/{consulta.replace(' ', '-')}-{i}.jpg" not in evitar]


class DesenhistaFalso:
    def __init__(self) -> None:
        self.htmls: list[str] = []

    async def desenhar(self, html: str, caminho_saida: Path) -> None:
        self.htmls.append(html)
        Path(caminho_saida).write_bytes(b"jpg")


PESQUISA_IA = {"resumo": "Justa causa é falta grave.", "base_legal": [{"lei": "CLT, art. 482", "o_que_diz": "lista"}],
               "pontos": ["atraso não é justa causa"], "cuidados": []}
TEXTOS_IA = {"chapeu": "Jornada", "palavra": "ATRASO", "frase": "não é *justa causa.*",
             "apoio": "Um atraso isolado não basta.", "referencia": "CLT, art. 482",
             "legenda": "Atrasou uma vez? Calma. #direitotrabalhista", "primeiro_comentario": "📚 Base legal: CLT, art. 482",
             "alt": "Relógio de ponto", "busca_foto": "time clock"}


def test_todos_os_estilos_tem_modelo_e_exemplo_que_cabe():
    for estilo in cat.ESTILOS.values():
        html = montar_html(estilo.id, estilo.exemplo, MARCA, "https://exemplo/foto.jpg")
        assert "letícia barros" in html.lower(), estilo.id  # alguns layouts escrevem o nome em caixa alta
        assert cat.conferir_textos(estilo, estilo.exemplo) == [], estilo.id
        assert estilo.familia, estilo.id
        assert set(estilo.exemplo) == {c.nome for c in estilo.campos}, estilo.id


def test_catalogo_tem_todos_os_lotes_aprovados():
    familias = {e.familia for e in cat.ESTILOS.values()}
    assert {"Manchete", "Papel e Ouro", "Palavra de Ouro", "Verbete", "Objeto em Cena", "Referências"} <= familias
    assert sum(e.familia == "Manchete" for e in cat.ESTILOS.values()) == 15  # 12 layouts escolhidos + papel + 2 sem foto
    assert sum(e.familia == "Referências" for e in cat.ESTILOS.values()) == 14
    assert "familia" in cat.obter("ref_checklist").resumo()


def test_asterisco_vira_italico_e_html_e_escapado():
    html = montar_html("palavra_de_ouro", {"palavra": "X", "frase": "se *paga.*", "apoio": "<script>x</script>"}, MARCA)
    assert "se <i>paga.</i>" in html
    assert "<script>x</script>" not in html


def test_foto_do_pexels_vem_leve():
    assert foto_leve("https://images.pexels.com/a.jpg").endswith("w=1400")
    assert foto_leve("https://outro.org/a.jpg") == "https://outro.org/a.jpg"


def test_conferir_aponta_limite_oab_e_hashtags():
    textos = {"chapeu": "J", "palavra": "GARANTIMOS A VITÓRIA", "frase": "x", "apoio": "y",
              "legenda": " ".join(f"#t{i}" for i in range(7))}
    motivos = " ".join(a["motivo"] for a in conferir("palavra_de_ouro", textos))
    assert "Palavra de ouro" in motivos
    assert "Promessa de resultado" in motivos
    assert "7 hashtags" in motivos


def test_marca_do_cliente_tira_titulo_e_usa_oab():
    tenant = Tenant(nome="Advogada Letícia Barros", slug="l", nicho="juridico")
    cfg = TenantConfig(voz={"oab": "OAB/ES 39.948"}, identidade_visual={})
    assert marca_do_cliente(tenant, cfg, "Trabalhista") == {"nome": "Letícia Barros", "registro": "OAB/ES 39.948",
                                                              "area": "Trabalhista", "retrato": "", "logo": ""}


def test_marca_do_cliente_leva_o_logotipo_cadastrado():
    tenant = Tenant(nome="Advogada Letícia Barros", slug="l", nicho="juridico")
    cfg = TenantConfig(voz={}, identidade_visual={"marca": {"logo": "logo-leticia.png"}})
    assert marca_do_cliente(tenant, cfg)["logo"] == "logo-leticia.png"


def test_assinatura_usa_o_logotipo_oficial_e_sem_ele_as_iniciais():
    """Pedido de 02/12/2026: o círculo com "LB" digitado não é o logotipo da Dra."""
    com = montar_html("classico_pergunta_foto", {}, {**MARCA, "logo": "logo-leticia.png"}, "https://x/foto.jpg")
    assert 'class="mono logo"' in com and "data:image/png;base64," in com
    assert ">LB<" not in com
    sem = montar_html("classico_pergunta_foto", {}, MARCA, "https://x/foto.jpg")
    assert ">LB<" in sem and 'class="mono logo"' not in sem
    # endereço da web também vale; arquivo que não existe cai nas iniciais
    assert 'src="https://site/logo.png"' in montar_html("ref_citacao", {}, {**MARCA, "logo": "https://site/logo.png"})
    assert ">LB<" in montar_html("ref_citacao", {}, {**MARCA, "logo": "nao-existe.png"})


@pytest.mark.anyio
async def test_estudio_pesquisa_escreve_e_desenha(tmp_path):
    ia = IAFalsa([PESQUISA_IA, TEXTOS_IA, TEXTOS_IA, TEXTOS_IA])  # o último: refação do gancho
    desenhista = DesenhistaFalso()
    estudio = Estudio(ia, BuscadorFalso(), FotosFalsas(), desenhista, tmp_path, "https://api/media")

    pesquisa = await estudio.pesquisar("atraso e justa causa", "Trabalhista")
    assert pesquisa["fontes"][0]["url"] == "https://planalto.gov.br/clt"
    assert "CLT art. 482" in ia.prompts[0]

    textos = await estudio.escrever("atraso", "Trabalhista", "palavra_de_ouro", pesquisa, {"principios": ["Sem juridiquês"]})
    assert textos["palavra"] == "ATRASO" and textos["legenda"].startswith("Atrasou")
    assert "Sem juridiquês" in ia.prompts[1] and '"palavra" (11 caracteres' in ia.prompts[1]
    assert "GANCHO ESCOLHIDO" not in ia.prompts[1]

    # Gancho escolhido na apuração (03/12/2026): a peça abre com ele.
    await estudio.escrever("atraso", "Trabalhista", "palavra_de_ouro", pesquisa, gancho="Três atrasos não dão justa causa.")
    assert "GANCHO ESCOLHIDO" in ia.prompts[2] and "Três atrasos não dão justa causa." in ia.prompts[2]

    fotos = await estudio.buscar_fotos(textos["busca_foto"])
    url = await estudio.desenhar("palavra_de_ouro", textos, MARCA, fotos[0]["url"])
    assert url.startswith("https://api/media/criacao-palavra_de_ouro-")
    assert (tmp_path / url.rsplit("/", 1)[1]).exists()
    assert "time-clock-0.jpg?auto=compress" in desenhista.htmls[0]


@pytest.mark.anyio
async def test_pesquisa_sem_busca_avisa(tmp_path):
    estudio = Estudio(IAFalsa([PESQUISA_IA]), None, None, DesenhistaFalso(), tmp_path, "https://api/media")
    assert "Busca na web desligada" in (await estudio.pesquisar("tema", "Direito"))["aviso"]


@pytest.fixture
async def logado(db_session):
    tenant = Tenant(nome="Advogada Letícia Barros", slug="leticia-barros", nicho="juridico")
    db_session.add(tenant)
    await db_session.flush()
    db_session.add(TenantConfig(tenant_id=tenant.id, voz={"oab": "OAB/ES 39.948"}, identidade_visual={},
                                ctas={}, regras_compliance={}, canais={}))
    user = User(tenant_id=tenant.id, email="l@example.com", nome="L", hashed_password=hash_password("s"), role="owner")
    db_session.add(user)
    await db_session.commit()
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


@pytest.mark.anyio
async def test_rota_cria_rascunho_redesenha_e_reescreve(client, db_session, logado, tmp_path):
    ia = IAFalsa([PESQUISA_IA, TEXTOS_IA, {**TEXTOS_IA, "destaque": "Ponto"}])
    desenhista = DesenhistaFalso()
    app.dependency_overrides[get_estudio] = lambda: Estudio(ia, BuscadorFalso(), FotosFalsas(), desenhista,
                                                            tmp_path, "https://api/media")

    estilos = (await client.get("/criacao/estilos", headers=logado)).json()
    assert {e["id"] for e in estilos} == set(cat.ESTILOS)

    r = await client.post("/criacao/rascunho", headers=logado,
                          json={"tema": "Atraso dá justa causa?", "area": "Trabalhista", "estilo": "palavra_de_ouro"})
    assert r.status_code == 201, r.text
    peca = r.json()
    assert peca["tipo"] == "estatico" and peca["status"] == "rascunho"
    corpo = peca["corpo"]
    assert corpo["origem"] == "criacao" and corpo["imagem"].startswith("https://api/media/criacao-")
    assert corpo["legenda"].startswith("Atrasou") and corpo["marca"]["nome"] == "Letícia Barros"
    assert len(peca["fotos"]) == 3 and corpo["avisos"] == []

    r = await client.post(f"/criacao/{peca['id']}/redesenhar", headers=logado,
                          json={"foto_url": peca["fotos"][2]["url"], "textos": {"frase": "não é *motivo.*"},
                                "estilo": "manchete_foto"})
    corpo2 = r.json()["corpo"]
    assert corpo2["estilo"] == "manchete_foto" and corpo2["foto"]["autor"] == "Fulana"
    assert corpo2["imagem"] != corpo["imagem"]
    assert corpo2["versoes_anteriores"][0]["imagem"] == corpo["imagem"]  # material pronto nunca some

    r = await client.post(f"/criacao/{peca['id']}/reescrever", headers=logado)
    assert r.json()["corpo"]["textos"]["destaque"] == "Ponto"  # reescreve no estilo atual (manchete_foto)
    assert "Manchete · foto" in ia.prompts[-1]

    lista = (await client.get("/criacao", headers=logado)).json()
    assert [p["id"] for p in lista] == [peca["id"]]

    r = await client.patch(f"/content/{peca['id']}", headers=logado, json={"status": "aprovado"})
    assert r.status_code == 200
    assert (await db_session.get(ContentPiece, __import__("uuid").UUID(peca["id"]))).status == "aprovado"


@pytest.mark.anyio
async def test_montar_guarda_texto_de_fora_sem_chamar_ia(client, logado, tmp_path):
    ia = IAFalsa([])  # se a rota chamasse a IA, o pop numa lista vazia quebraria o teste
    desenhista = DesenhistaFalso()
    app.dependency_overrides[get_estudio] = lambda: Estudio(ia, None, None, desenhista, tmp_path, "https://api/media")

    guia = (await client.get("/criacao/guia", headers=logado)).json()
    assert guia["marca"]["registro"] == "OAB/ES 39.948" and "Provimento 205" in guia["regras"]
    assert len(guia["estilos"]) == len(cat.ESTILOS)

    r = await client.post("/criacao/montar", headers=logado, json={
        "tema": "Atraso e justa causa", "area": "Trabalhista", "estilo": "verbete", "autor": "claude-mcp",
        "textos": {"termo": "Justa causa", "silabas": "jus·ta cau·sa", "classe": "loc. subst.",
                   "definicao": "Falta grave.", "definicao2": "CLT, art. 482.", "exemplo": "Ex.: atraso isolado não é."},
        "legenda": "Legenda escrita pelo Claude.", "foto_url": "https://images.pexels.com/x.jpg", "foto_autor": "Ana"})
    assert r.status_code == 201, r.text
    corpo = r.json()["corpo"]
    assert corpo["autor"] == "claude-mcp" and corpo["legenda"] == "Legenda escrita pelo Claude."
    assert corpo["textos"]["termo"] == "Justa causa" and corpo["foto"]["autor"] == "Ana"
    assert ia.prompts == [] and "x.jpg?auto=compress" in desenhista.htmls[0]


@pytest.mark.anyio
async def test_assuntos_do_planejamento_e_pesquisados_viram_post(client, db_session, logado, tmp_path):
    from sqlalchemy import select

    from app.models.pauta import Pauta

    tenant_id = (await db_session.execute(select(Tenant.id))).scalar_one()
    jornalista = Pauta(tenant_id=tenant_id, titulo="Nova regra da escala 5x2", angulo="direitos", area="Trabalhista",
                       origem="jornalista", fonte="TST", relevante_para_conteudo=True, status="sugerida",
                       apuracao={"gancho": "Decreto assinado.", "fatos": "Vale em 2027.",
                                 "fontes": [{"nome": "TST", "url": "https://tst.jus.br/x"}],
                                 "verificacao": {"nivel": "oficial"},
                                 "formatos": {"pergunta": "A escala 5x2 já vale?", "frase": "Descanso é direito."}})
    descartada = Pauta(tenant_id=tenant_id, titulo="Velha", angulo="direitos", area="X", origem="manual",
                       fonte="m", relevante_para_conteudo=True, status="descartada")
    db_session.add_all([jornalista, descartada])
    await db_session.commit()

    ia = IAFalsa([PESQUISA_IA, TEXTOS_IA])
    app.dependency_overrides[get_estudio] = lambda: Estudio(ia, BuscadorFalso(), FotosFalsas(), DesenhistaFalso(),
                                                            tmp_path, "https://api/media")
    plan = (await client.get("/criacao/assuntos?grupo=planejamento", headers=logado)).json()
    assert [a["titulo"] for a in plan] == ["Nova regra da escala 5x2"] and plan[0]["rotulo"] == "Jornalista"

    detalhe = (await client.get(f"/criacao/assuntos/{plan[0]['id']}", headers=logado)).json()
    assert detalhe["pesquisa"]["resumo"] == "Decreto assinado. Vale em 2027."
    assert detalhe["pesquisa"]["fontes"][0] == {"titulo": "TST", "url": "https://tst.jus.br/x", "trecho": ""}
    # formatos sugeridos pelo Jornalista seguem para a Criação (ela propõe o estilo de cada um)
    assert detalhe["formatos"] == {"pergunta": "A escala 5x2 já vale?", "frase": "Descanso é direito."}

    # gerar a partir da pauta do Planejamento: não pesquisa de novo e liga a peça à pauta
    r = await client.post("/criacao/rascunho", headers=logado, json={
        "tema": "Nova regra da escala 5x2", "estilo": "palavra_de_ouro", "pauta_id": plan[0]["id"]})
    assert r.status_code == 201, r.text
    assert len(ia.prompts) == 1 and "Decreto assinado" in ia.prompts[0]  # só a escrita chamou a IA
    await db_session.refresh(jornalista)
    assert jornalista.status == "em_producao"
    plan = (await client.get("/criacao/assuntos?grupo=planejamento", headers=logado)).json()
    assert plan[0]["pecas"] == 1

    # pesquisa feita na Criação fica guardada em "pesquisados"
    ia.respostas = [PESQUISA_IA]
    p = (await client.post("/criacao/pesquisar", headers=logado, json={"tema": "Atraso e justa causa"})).json()
    pesq = (await client.get("/criacao/assuntos?grupo=pesquisados&busca=atraso", headers=logado)).json()
    assert [a["id"] for a in pesq] == [p["pauta_id"]]
    reaberta = (await client.get(f"/criacao/assuntos/{p['pauta_id']}", headers=logado)).json()["pesquisa"]
    assert reaberta["resumo"] == "Justa causa é falta grave." and reaberta["fontes"][0]["url"].startswith("https://planalto")


@pytest.mark.anyio
async def test_rota_recusa_estilo_desconhecido(client, logado, tmp_path):
    app.dependency_overrides[get_estudio] = lambda: Estudio(IAFalsa([]), None, None, DesenhistaFalso(),
                                                            tmp_path, "https://api/media")
    r = await client.post("/criacao/rascunho", headers=logado, json={"tema": "Tema qualquer", "estilo": "nenhum"})
    assert r.status_code == 422


@pytest.mark.anyio
async def test_previa_do_estilo_usa_o_exemplo_e_fica_guardada(client, logado, tmp_path):
    """Prévia do modelo antes de gerar (pedido de 01/12/2026): desenha o exemplo uma vez e reaproveita."""
    desenhista = DesenhistaFalso()
    app.dependency_overrides[get_estudio] = lambda: Estudio(IAFalsa([]), None, FotosFalsas(), desenhista,
                                                            tmp_path, "https://api/media")

    r = await client.get("/criacao/estilos/manchete_faixa/previa", headers=logado)
    assert r.status_code == 200, r.text
    imagem = r.json()["imagem"]
    assert imagem.startswith("https://api/media/previa-manchete_faixa-")
    assert len(desenhista.htmls) == 1 and "obrigatório?" in desenhista.htmls[0]  # texto do exemplo
    assert "data:image/jpeg;base64," in desenhista.htmls[0]  # foto de exemplo fixa, não a busca no banco

    r = await client.get("/criacao/estilos/manchete_faixa/previa", headers=logado)
    assert r.json()["imagem"] == imagem and len(desenhista.htmls) == 1  # não desenha de novo

    r = await client.get("/criacao/estilos/nenhum/previa", headers=logado)
    assert r.status_code == 404


@pytest.mark.anyio
async def test_ajuste_pedido_na_programacao_e_corrigido_na_criacao(client, db_session, logado, tmp_path):
    """Pedido de 02/12/2026: "Pedir ajuste" leva à Criação, onde ela escreve a correção e a IA refaz ali mesmo."""
    corrigido = {**TEXTOS_IA, "palavra": "FALTA", "legenda": "Faltou uma vez? Calma."}
    ia = IAFalsa([PESQUISA_IA, TEXTOS_IA, corrigido])
    app.dependency_overrides[get_estudio] = lambda: Estudio(ia, BuscadorFalso(), FotosFalsas(), DesenhistaFalso(),
                                                            tmp_path, "https://api/media")
    peca = (await client.post("/criacao/rascunho", headers=logado, json={
        "tema": "Atraso dá justa causa?", "area": "Trabalhista", "estilo": "palavra_de_ouro"})).json()

    # a Programação abre a peça na Criação pelo id
    aberta = await client.get(f"/criacao/{peca['id']}", headers=logado)
    assert aberta.status_code == 200
    assert aberta.json()["corpo"]["textos"]["palavra"] == "ATRASO" and len(aberta.json()["fotos"]) == 3

    await client.patch(f"/content/{peca['id']}", headers=logado, json={"status": "ajuste"})
    foto_antes = aberta.json()["corpo"]["foto"]["url"]
    r = await client.post(f"/criacao/{peca['id']}/reescrever", headers=logado,
                          json={"pedido": "Trocar ATRASO por FALTA e deixar a legenda mais curta"})
    assert r.status_code == 200, r.text
    novo = r.json()
    assert "Trocar ATRASO por FALTA" in ia.prompts[-1]
    assert '"palavra": "ATRASO"' in ia.prompts[-1]  # a IA vê o texto atual e corrige em cima dele
    assert novo["corpo"]["textos"]["palavra"] == "FALTA" and novo["corpo"]["legenda"].startswith("Faltou")
    assert novo["corpo"]["foto"]["url"] == foto_antes  # a foto fica
    assert novo["status"] == "rascunho"  # corrigida, volta para aprovar
    assert novo["corpo"]["ajustes"][-1]["texto"].startswith("Trocar ATRASO")


@pytest.mark.anyio
async def test_peca_de_fora_da_criacao_nao_abre_na_criacao(client, db_session, logado):
    from app.models.pauta import Pauta

    user_tenant = (await db_session.execute(__import__("sqlalchemy").select(Tenant))).scalars().first()
    pauta = Pauta(tenant_id=user_tenant.id, titulo="Reels", angulo="direitos", area="Família", origem="manual",
                  fonte="x", status="em_producao")
    db_session.add(pauta)
    await db_session.flush()
    reels = ContentPiece(tenant_id=user_tenant.id, pauta_id=pauta.id, tipo="reels", status="rascunho", versao=1,
                         corpo={"video": "https://x/v.mp4", "legenda": "oi"})
    db_session.add(reels)
    await db_session.commit()
    assert (await client.get(f"/criacao/{reels.id}", headers=logado)).status_code == 404


async def _peca_aprovada_na_agenda(db_session, status="aprovado", avisos=()):
    from datetime import date, timedelta

    from sqlalchemy import select

    from app.models.pauta import Pauta
    from app.models.scheduled_post import ScheduledPost

    tenant = (await db_session.execute(select(Tenant))).scalars().first()
    pauta = Pauta(tenant_id=tenant.id, titulo="Atraso", angulo="direitos", area="Trabalhista", origem="criacao",
                  fonte="x", status="em_producao")
    db_session.add(pauta)
    await db_session.flush()
    peca = ContentPiece(tenant_id=tenant.id, pauta_id=pauta.id, tipo="estatico", status=status, versao=1,
                        corpo={"origem": "criacao", "estilo": "palavra_de_ouro", "imagem": "https://api/media/a.jpg",
                               "legenda": "L", "avisos": list(avisos)})
    db_session.add(peca)
    await db_session.flush()
    sp = ScheduledPost(tenant_id=tenant.id, content_piece_id=peca.id, titulo="Atraso", canal="instagram",
                       formato="post", data_agendada=date.today() + timedelta(days=5), horario="12:00", status="pronto")
    db_session.add(sp)
    await db_session.commit()
    return peca, sp


@pytest.mark.anyio
async def test_postar_agora_publica_na_hora_fora_da_fila_do_robo(client, db_session, logado, monkeypatch):
    from app.services import instagram_publisher

    peca, sp = await _peca_aprovada_na_agenda(db_session)
    visto = {}

    async def publicar_falso(db, agendamento, piece, renderizador=None):
        visto["status"] = agendamento.status  # o robô só pega "pronto": não sai em dobro
        agendamento.status, piece.status = "publicado", "publicado"
        await db.commit()
        return "ig_1"

    monkeypatch.setattr(instagram_publisher, "publicar_agora", publicar_falso)
    r = await client.post(f"/criacao/{peca.id}/postar-agora", headers=logado)
    assert r.status_code == 200, r.text
    assert r.json()["post_id"] == "ig_1" and visto["status"] == "publicando"
    await db_session.refresh(sp)
    from app.services.agendamento_horario import hoje_brasilia
    assert sp.data_agendada == hoje_brasilia() and sp.status == "publicado"
    assert (await client.post(f"/criacao/{peca.id}/postar-agora", headers=logado)).status_code == 422


@pytest.mark.anyio
async def test_postar_agora_que_falha_volta_para_a_data_de_antes(client, db_session, logado, monkeypatch):
    from app.services import instagram_publisher

    peca, sp = await _peca_aprovada_na_agenda(db_session)
    data_antes = sp.data_agendada

    async def recusa(db, agendamento, piece, renderizador=None):
        raise instagram_publisher.NaoPublicou("O Instagram desta conta não está conectado.")

    monkeypatch.setattr(instagram_publisher, "publicar_agora", recusa)
    r = await client.post(f"/criacao/{peca.id}/postar-agora", headers=logado)
    assert r.status_code == 502 and "não está conectado" in r.json()["detail"]
    await db_session.refresh(sp)
    assert (sp.data_agendada, sp.horario, sp.status) == (data_antes, "12:00", "pronto")


@pytest.mark.anyio
async def test_postar_agora_recusa_rascunho_e_peca_com_bloqueio(client, db_session, logado):
    rascunho, _ = await _peca_aprovada_na_agenda(db_session, status="rascunho")
    assert (await client.post(f"/criacao/{rascunho.id}/postar-agora", headers=logado)).status_code == 422
    bloqueada, _ = await _peca_aprovada_na_agenda(db_session, avisos=[{"nivel": "bloqueia", "motivo": "OAB"}])
    assert (await client.post(f"/criacao/{bloqueada.id}/postar-agora", headers=logado)).status_code == 422


GANCHO_EX = "Meu ex pode me cobrar aluguel se moro com nossos filhos na antiga casa?"
EXTRAS = {"legenda": "L", "primeiro_comentario": "C", "alt": "A", "busca_foto": "house keys"}
CHAMADA_ERRADA = {"linha": "Pais separados", "titulo": "EX-CÔNJUGE NÃO PAGA ALUGUEL", "fecho": "como funciona?",
                  "clausula1": "Cuidados", "clausula2": "STJ decide", **EXTRAS}
CHAMADA_CERTA = {"linha": "Meu ex pode me cobrar", "titulo": "ALUGUEL SE MORO COM OS FILHOS", "fecho": "na antiga casa?",
                 "clausula1": "Cuidados", "clausula2": "STJ decide", **EXTRAS}


@pytest.mark.anyio
async def test_gancho_escolhido_vai_para_os_campos_da_chamada(tmp_path):
    ia = IAFalsa([CHAMADA_CERTA])
    estudio = Estudio(ia, None, None, DesenhistaFalso(), tmp_path, "https://api/media")
    textos = await estudio.escrever("Aluguel", "Família", "manchete_caderno", {"resumo": "x"}, gancho=GANCHO_EX)
    assert len(ia.prompts) == 1 and textos["titulo"] == "ALUGUEL SE MORO COM OS FILHOS"
    regra = ia.prompts[0].split("GANCHO ESCOLHIDO")[1]
    assert GANCHO_EX in regra and '"linha"' in regra and '"fecho"' in regra and '"clausula1"' not in regra


@pytest.mark.anyio
async def test_ia_que_troca_o_gancho_e_mandada_refazer(tmp_path):
    """Caso real de 08/12/2026: gancho do ex e aluguel virou "EX-CÔNJUGE NÃO PAGA ALUGUEL"."""
    ia = IAFalsa([CHAMADA_ERRADA, CHAMADA_CERTA])
    estudio = Estudio(ia, None, None, DesenhistaFalso(), tmp_path, "https://api/media")
    textos = await estudio.escrever("Aluguel", "Família", "manchete_caderno", {"resumo": "x"}, gancho=GANCHO_EX)
    assert len(ia.prompts) == 2 and "VOCÊ NÃO USOU O GANCHO" in ia.prompts[1]
    assert (textos["linha"], textos["fecho"]) == ("Meu ex pode me cobrar", "na antiga casa?")


def test_conferencia_do_gancho_ignora_acento_caixa_e_artigo():
    from app.criacao.estudio import gancho_usado
    estilo = cat.ESTILOS["manchete_caderno"]
    assert gancho_usado(estilo, CHAMADA_CERTA, GANCHO_EX)
    assert not gancho_usado(estilo, CHAMADA_ERRADA, GANCHO_EX)
