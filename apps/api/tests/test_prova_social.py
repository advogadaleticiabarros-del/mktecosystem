"""Prova social: avaliação do Google → peça de feed ou Stories na identidade de cada conta (09/12/2026)."""
import uuid
from pathlib import Path

import pytest

from app.core.security import create_access_token, hash_password
from app.criacao import prova_social as ps
from app.criacao.arte import montar_html
from app.criacao.estudio import Estudio
from app.main import app
from app.models.social_metric import SocialMetric
from app.models.tenant import Tenant, TenantConfig
from app.models.user import User
from app.routers.criacao import get_estudio
from app.services.central_google import TIPO_PAINEL

LETICIA = {"cores": {"fundo_escuro": "#231E1A", "dourado": "#C9A962", "areia": "#E8DED1", "areia_light": "#F2EBE0",
                     "branco": "#FAF6F0", "cafe": "#3D2B1F", "whatsapp": "#25D366"},
           "fontes": {"titulo_grande": "EB Garamond", "subtitulo": "Playfair Display", "corpo": "Inter"}}
RAFA = {"cores": {"blush": "#FFF5F5", "petala": "#FBE6E8", "rose": "#C47E73", "vinho": "#6E3B47", "pink": "#E0558C",
                  "texto": "#4B3B3E"},
        "fontes": {"marca": "Cormorant Garamond", "titulos": "Playfair Display", "texto": "Montserrat"}}

LONGA = ("Atendimento impecável do começo ao fim. A Rafa explicou cada etapa do protocolo e tirou todas as minhas "
         "dúvidas com muita paciência. Saí de lá sabendo exatamente como cuidar da pele em casa. " * 4).strip()
AVALIACOES = [
    {"name": "accounts/1/locations/2/reviews/a", "autor": "Mariana Souza Lima", "nota": 5,
     "comentario": "Fui muito bem atendida. Explicou tudo com calma.", "criada_em": "2026-11-20T12:00:00Z",
     "resposta": None},
    {"name": "accounts/1/locations/2/reviews/b", "autor": "João", "nota": 2, "comentario": "Atrasou.",
     "criada_em": "2026-11-01T12:00:00Z", "resposta": None},
    {"name": "accounts/1/locations/2/reviews/c", "autor": "Ana P", "nota": 5, "comentario": "",
     "criada_em": "2026-10-01T12:00:00Z", "resposta": None},
    {"name": "accounts/1/locations/2/reviews/d", "autor": "Carla Dias", "nota": 4, "comentario": LONGA,
     "criada_em": "2026-09-03T12:00:00Z", "resposta": None},
]


class IAFalsa:
    def __init__(self) -> None:
        self.prompts: list[str] = []

    async def generate_json(self, prompt: str) -> dict:
        self.prompts.append(prompt)
        return {"legenda": f"Legenda {len(self.prompts)}", "primeiro_comentario": "💬 E você?", "alt": "Avaliação"}


class DesenhistaFalso:
    def __init__(self) -> None:
        self.htmls: list[str] = []

    async def desenhar(self, html, caminho_saida, largura=1080, altura=1440, paginas=1, acabamento=True):
        self.htmls.append(html)
        Path(caminho_saida).write_bytes(b"jpg")
        return [Path(caminho_saida)]


# ------------------------------------------------------------------ módulo

def test_paleta_tira_fundo_texto_e_destaque_da_marca():
    p = ps.paleta(LETICIA)
    assert p["fundo"] == "#FAF6F0" and p["texto"] == "#231E1A" and p["destaque"] == "#C9A962"
    assert ps.contraste(p["fundo"], p["texto"]) >= 7 and ps.contraste(p["superficie"], p["texto"]) >= 7
    r = ps.paleta(RAFA)
    assert r["fundo"] == "#FFF5F5" and r["destaque"] == "#C47E73"  # rosé (assinatura), nunca o pink de oferta
    assert ps.paleta({})["fundo"] and ps.paleta({"prova_social": {"destaque": "#123456"}})["destaque"] == "#123456"


def test_fontes_da_conta():
    assert ps.fontes(LETICIA) == {"titulo": "EB Garamond", "corpo": "Inter"}
    assert ps.fontes(RAFA) == {"titulo": "Playfair Display", "corpo": "Montserrat"}
    assert ps.fontes({"fontes": {"titulo": "x</style>"}})["titulo"] == "Playfair Display"  # nada estranho na arte


def test_nome_curto_e_trecho():
    assert ps.nome_curto("Mariana Souza Lima") == "Mariana L."
    assert ps.nome_curto("joão") == "João"
    assert ps.nome_curto("A Google User") == "Cliente"
    texto, cortado = ps.trecho(LONGA, 360)
    assert cortado and len(texto) <= 362 and texto.endswith("…") and LONGA.startswith(texto[:-2].rstrip())
    assert ps.trecho("Curto.", 360) == ("Curto.", False)


def test_arte_usa_cores_e_fontes_da_conta_e_escapa_o_texto():
    estilo = ps.estilo(ps.IDS["stories"], RAFA)
    assert estilo.formato == "vertical" and estilo.tipo_peca == "story" and not estilo.acabamento
    textos = ps.textos({**AVALIACOES[0], "comentario": "<script>x</script> Ótimo!"}, estilo)
    html = montar_html(estilo, textos, {"nome": "Rafaela Diniz"})
    assert "#C47E73" in html and "'Montserrat'" in html and "fonts.googleapis.com" in html
    assert "<script>x</script>" not in html and "Mariana L." in html and "Rafaela Diniz" in html
    assert "[[" not in html
    feed = ps.estilo(ps.IDS["feed"], LETICIA)
    assert feed.tamanho == (1080, 1350) and "fonts.googleapis.com" not in montar_html(feed, textos, {})


def test_advocacia_bloqueia_e_outros_ramos_nao():
    juridico = type("N", (), {"id": "juridico"})()
    estetica = type("N", (), {"id": "estetica"})()
    assert ps.avisos(ps.IDS["feed"], {}, juridico)[0]["nivel"] == "bloqueia"
    assert ps.avisos(ps.IDS["feed"], {}, estetica) == []
    assert ps.avisos("manchete_foto", {}, juridico) == []


# ------------------------------------------------------------------ rotas

async def _conta(db, nicho: str, identidade: dict) -> dict:
    tenant = Tenant(nome="Rafaela Diniz" if nicho != "juridico" else "Advogada Letícia Barros",
                    slug=f"c-{uuid.uuid4().hex[:6]}", nicho=nicho)
    db.add(tenant)
    await db.flush()
    db.add(TenantConfig(tenant_id=tenant.id, voz={}, identidade_visual=identidade, ctas={}, regras_compliance={},
                        canais={}))
    db.add(SocialMetric(tenant_id=tenant.id, tipo=TIPO_PAINEL, metricas={"avaliacoes": {"lista": AVALIACOES}}))
    user = User(tenant_id=tenant.id, email=f"{uuid.uuid4().hex[:6]}@ex.com", nome="U",
                hashed_password=hash_password("s"), role="owner")
    db.add(user)
    await db.commit()
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


@pytest.mark.anyio
async def test_estetica_produz_feed_e_stories_sem_mexer_no_depoimento(client, db_session, tmp_path):
    ia, desenhista = IAFalsa(), DesenhistaFalso()
    app.dependency_overrides[get_estudio] = lambda: Estudio(ia, None, None, desenhista, tmp_path, "https://api/media")
    h = await _conta(db_session, "estetica", RAFA)

    lista = (await client.get("/criacao/prova-social/avaliacoes", headers=h)).json()
    assert [a["name"][-1] for a in lista["avaliacoes"]] == ["a", "d"]  # só 4-5 estrelas e com texto
    assert lista["bloqueada"] is False and lista["avaliacoes"][0]["autor"] == "Mariana L."

    r = await client.post("/criacao/prova-social", headers=h, json={"avaliacao": AVALIACOES[0]["name"]})
    assert r.status_code == 201, r.text
    peca = r.json()
    corpo = peca["corpo"]
    assert peca["tipo"] == "estatico" and peca["status"] == "rascunho" and peca["estilo"]["familia"] == "Prova social"
    assert corpo["textos"]["depoimento"] == AVALIACOES[0]["comentario"] and corpo["textos"]["autor"] == "Mariana L."
    assert corpo["legenda"] == "Legenda 1" and corpo["avisos"] == [] and "#C47E73" in desenhista.htmls[-1]

    # Ninguém edita o depoimento; a legenda pode mudar
    r = await client.post(f"/criacao/{peca['id']}/redesenhar", headers=h,
                          json={"textos": {"depoimento": "Inventado", "legenda": "Nova"}})
    assert r.json()["corpo"]["textos"]["depoimento"] == AVALIACOES[0]["comentario"]
    assert r.json()["corpo"]["legenda"] == "Nova"
    r = await client.post(f"/criacao/{peca['id']}/redesenhar", headers=h, json={"estilo": "manchete_foto"})
    assert r.status_code == 422

    r = await client.post(f"/criacao/{peca['id']}/reescrever", headers=h, json={"pedido": "mais curta"})
    assert r.json()["corpo"]["textos"]["depoimento"] == AVALIACOES[0]["comentario"]
    assert "mais curta" in ia.prompts[-1] and AVALIACOES[0]["comentario"] in ia.prompts[-1]

    r = await client.post("/criacao/prova-social", headers=h, json={"avaliacao": AVALIACOES[3]["name"],
                                                                     "formato": "stories"})
    story = r.json()
    assert story["tipo"] == "story" and story["corpo"]["textos"]["depoimento"].endswith("…")
    assert [a["nivel"] for a in story["corpo"]["avisos"]] == ["atencao"]

    r = await client.patch(f"/content/{peca['id']}", headers=h, json={"status": "aprovado"})
    assert r.status_code == 200


@pytest.mark.anyio
async def test_avaliacao_que_nao_serve_ou_de_outra_conta(client, db_session, tmp_path):
    app.dependency_overrides[get_estudio] = lambda: Estudio(IAFalsa(), None, None, DesenhistaFalso(), tmp_path, "x")
    h = await _conta(db_session, "estetica", RAFA)
    r = await client.post("/criacao/prova-social", headers=h, json={"avaliacao": AVALIACOES[1]["name"]})
    assert r.status_code == 422  # 2 estrelas
    r = await client.post("/criacao/prova-social", headers=h, json={"avaliacao": "accounts/9/locations/9/reviews/z"})
    assert r.status_code == 404


@pytest.mark.anyio
async def test_advocacia_faz_a_peca_mas_ela_fica_bloqueada(client, db_session, tmp_path):
    app.dependency_overrides[get_estudio] = lambda: Estudio(IAFalsa(), None, None, DesenhistaFalso(), tmp_path, "x")
    h = await _conta(db_session, "juridico", LETICIA)
    lista = (await client.get("/criacao/prova-social/avaliacoes", headers=h)).json()
    assert lista["bloqueada"] is True and "Provimento 205" in lista["motivo"]
    peca = (await client.post("/criacao/prova-social", headers=h, json={"avaliacao": AVALIACOES[0]["name"]})).json()
    assert any(a["nivel"] == "bloqueia" and "Provimento 205" in a["motivo"] for a in peca["corpo"]["avisos"])
    r = await client.post(f"/criacao/{peca['id']}/redesenhar", headers=h, json={"textos": {"legenda": "Outra"}})
    assert any(a["nivel"] == "bloqueia" for a in r.json()["corpo"]["avisos"])  # o bloqueio não some ao redesenhar
