import json

import httpx
import pytest

from app.integrations.social.google_api import GoogleApi
from app.nicho import nicho_do_cliente
from app.services import gestao_google as g


def _api(handler) -> GoogleApi:
    return GoogleApi("t", transport=httpx.MockTransport(handler))


@pytest.mark.anyio
async def test_publicar_post_com_botao_e_foto():
    pedidos = []

    def handler(request):
        pedidos.append(request)
        return httpx.Response(200, json={"name": "accounts/1/locations/2/localPosts/9", "searchUrl": "https://g/p"})

    resultado = await g.publicar_post(_api(handler), "accounts/1", "locations/2", "A lei prevê estabilidade.",
                                      "LEARN_MORE", "https://site/blog", "https://api/media/a.jpg")
    assert resultado == {"name": "accounts/1/locations/2/localPosts/9", "link": "https://g/p"}
    corpo = json.loads(pedidos[0].content)
    assert str(pedidos[0].url) == "https://mybusiness.googleapis.com/v4/accounts/1/locations/2/localPosts"
    assert corpo["callToAction"] == {"actionType": "LEARN_MORE", "url": "https://site/blog"}
    assert corpo["media"] == [{"mediaFormat": "PHOTO", "sourceUrl": "https://api/media/a.jpg"}]


@pytest.mark.anyio
async def test_texto_proibido_pela_oab_nao_chega_no_google():
    def handler(request):
        raise AssertionError("não deveria chamar o Google")

    with pytest.raises(g.TextoBloqueadoOab):
        await g.publicar_post(_api(handler), "a", "l", "Consulta grátis, ganhe sua causa!")
    with pytest.raises(g.TextoBloqueadoOab):
        await g.responder_avaliacao(_api(handler), "a/l/reviews/1", "Que bom que ganhamos seu processo!")


@pytest.mark.anyio
async def test_editar_perfil_so_muda_o_que_foi_passado_e_preserva_servicos_estruturados():
    pedidos = []

    def handler(request):
        pedidos.append(request)
        if request.method == "GET":
            return httpx.Response(200, json={
                "categories": {"primaryCategory": {"name": "categories/gcid:labor_relations_attorney"}},
                "serviceItems": [{"structuredServiceItem": {"serviceTypeId": "job_x"}},
                                 {"freeFormServiceItem": {"label": {"displayName": "Velho"}}}],
            })
        return httpx.Response(200, json={})

    mascara = await g.editar_perfil(_api(handler), "locations/2", site="https://s/?utm_source=google",
                                    servicos=[{"nome": "Rescisão indireta", "descricao": "Quando a empresa erra."}])
    assert mascara == ["websiteUri", "serviceItems"]
    patch = pedidos[-1]
    assert patch.method == "PATCH" and patch.url.params["updateMask"] == "websiteUri,serviceItems"
    itens = json.loads(patch.content)["serviceItems"]
    assert itens[0] == {"structuredServiceItem": {"serviceTypeId": "job_x"}}
    assert itens[1]["freeFormServiceItem"]["category"] == "categories/gcid:labor_relations_attorney"
    assert itens[1]["freeFormServiceItem"]["label"]["displayName"] == "Rescisão indireta"
    assert len(itens) == 2


@pytest.mark.anyio
async def test_definir_botao_atualiza_o_existente():
    pedidos = []

    def handler(request):
        pedidos.append(request)
        if request.method == "GET":
            return httpx.Response(200, json={"placeActionLinks": [
                {"name": "locations/2/placeActionLinks/5", "placeActionType": "APPOINTMENT", "isEditable": True}]})
        return httpx.Response(200, json={"name": "locations/2/placeActionLinks/5"})

    await g.definir_botao(_api(handler), "locations/2", "APPOINTMENT", "https://wa.me/1")
    assert pedidos[-1].method == "PATCH"
    assert str(pedidos[-1].url).startswith("https://mybusinessplaceactions.googleapis.com/v1/locations/2/placeActionLinks/5")


class IaFalsa:
    def __init__(self, respostas):
        self.respostas = list(respostas)
        self.prompts = []

    async def generate_text(self, prompt):
        self.prompts.append(prompt)
        return self.respostas.pop(0)

    async def generate_json(self, prompt):
        return {}


@pytest.mark.anyio
async def test_rascunho_da_ia_e_refeito_quando_fere_a_oab():
    ia = IaFalsa(["Obrigada! Que bom que seu processo deu certo.", "Obrigada pela confiança, Ana!"])
    quem = g.quem_escreve(nicho_do_cliente("juridico"), "Ana Lima", "OAB/XX 1")
    texto = await g.sugerir_resposta(ia, {"autor": "Ana", "nota": 5, "comentario": "Ótima"}, quem)
    assert texto == "Obrigada pela confiança, Ana!"
    assert "recusada" in ia.prompts[1]


@pytest.mark.anyio
async def test_sugestoes_escrevem_em_nome_do_proprio_cliente():
    """Cliente de outro ramo: o texto sai em nome dele, com as regras do ramo dele, sem a advocacia."""
    quem = g.quem_escreve(nicho_do_cliente("estetica"), "Clara Souza")
    ia = IaFalsa(["Obrigada, Bia!", "Descrição.", "Post."])
    await g.sugerir_resposta(ia, {"autor": "Bia", "nota": 5, "comentario": "Amei"}, quem)
    await g.sugerir_descricao(ia, {"cidade": "Serra", "descricao": "", "servicos": []}, [], quem)
    await g.sugerir_post(ia, "limpeza de pele", quem)
    for prompt in ia.prompts:
        assert "Clara Souza" in prompt and "esteticista" in prompt
        for alheio in ("Letícia", "OAB", "advogad", "escritório", "Dra."):
            assert alheio not in prompt, (alheio, prompt[:300])


@pytest.mark.anyio
async def test_resposta_usa_a_voz_da_conta_o_comentario_e_o_lugar():
    """A resposta sai com os princípios e frases da própria conta, parte do que a pessoa escreveu, cita o lugar
    uma vez (busca local do Google) e não repete as respostas já publicadas."""
    voz = {"principios": ["Tom próximo e carinhoso"], "proibicoes": ["Nunca prometer resultado"],
           "frases_exemplo": ["Cuidar de você é o que me move."]}
    quem = g.quem_escreve(nicho_do_cliente("estetica"), "Clara Souza", voz=voz)
    ia = IaFalsa(["Obrigada, Bia!"])
    perfil = {"cidade": "Vitória", "area_atendimento": ["São Pedro"], "categoria_principal": "Clínica de estética",
              "servicos": [{"nome": "Limpeza de pele"}]}
    await g.sugerir_resposta(ia, {"autor": "Bia Lima", "nota": 5, "comentario": "A melhor de São Pedro"}, quem,
                             perfil=perfil, ja_publicadas=["Muito obrigada pelo seu carinho, Ana!"])
    prompt = ia.prompts[0]
    for trecho in ("Tom próximo e carinhoso", "Nunca prometer resultado", "Cuidar de você é o que me move.",
                   "A melhor de São Pedro", "Vitória", "São Pedro", "Limpeza de pele",
                   "Muito obrigada pelo seu carinho, Ana!", "Bia"):
        assert trecho in prompt, trecho
    assert 'assina com "eu"' not in prompt  # gerava "Um abraço, eu."


def test_quem_escreve_confere_com_as_regras_do_ramo():
    estetica = g.quem_escreve(nicho_do_cliente("estetica"), "Clara Souza")
    assert any("garantid" in p["trecho"].lower() for p in estetica.verificar("Resultado garantido!", "geral"))
    juridico = g.quem_escreve(nicho_do_cliente("juridico"), "Ana Lima", "OAB/XX 1")
    assert "Ana Lima" in juridico.voz and "OAB/XX 1" in juridico.voz


@pytest.mark.anyio
async def test_eventos_principais_cria_so_os_que_faltam():
    pedidos = []

    def handler(request):
        pedidos.append(request)
        if request.method == "GET":
            return httpx.Response(200, json={"keyEvents": [{"eventName": "generate_lead"}, {"eventName": "purchase"}]})
        return httpx.Response(200, json={"eventName": json.loads(request.content)["eventName"]})

    r = await g.garantir_eventos_principais(_api(handler), "properties/7",
                                            ["contato_whatsapp", "contato_ligacao", "generate_lead"])
    assert r == {"ja_existiam": ["generate_lead"], "criados": ["contato_whatsapp", "contato_ligacao"]}
    posts = [p for p in pedidos if p.method == "POST"]
    assert [json.loads(p.content) for p in posts] == [
        {"eventName": "contato_whatsapp", "countingMethod": "ONCE_PER_EVENT"},
        {"eventName": "contato_ligacao", "countingMethod": "ONCE_PER_EVENT"},
    ]
    assert str(posts[0].url) == "https://analyticsadmin.googleapis.com/v1beta/properties/7/keyEvents"


def test_comentario_sem_a_traducao_do_google():
    assert g._comentario_original("Super recomendo! (Translated by Google) I highly recommend it!") == "Super recomendo!"
    assert g._comentario_original("(Translated by Google) Great\n\n(Original)\nÓtima") == "Ótima"
