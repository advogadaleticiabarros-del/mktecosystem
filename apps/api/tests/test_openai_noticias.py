import json

import httpx
import pytest

from app.integrations.noticias.openai_noticias import OpenAINoticias

TEXTO = (
    "- O TST garantiu estabilidade à gestante em contrato temporário em 07/10 ([tst.jus.br](https://www.tst.jus.br/n1?utm_source=openai)).\n"
    "- O INSS mudou a perícia em 06/10 ([gov.br](https://www.gov.br/inss/n2?utm_source=openai)).\n"
    "- Um link solto sem citação: https://inventado.com/x"
)


def _resposta():
    def anot(url, titulo):
        i = TEXTO.index(url)
        return {"type": "url_citation", "url": url, "title": titulo, "start_index": i - 15, "end_index": i + len(url)}

    return {
        "output": [
            {"type": "web_search_call", "status": "completed"},
            {"type": "message", "content": [{
                "type": "output_text", "text": TEXTO,
                "annotations": [
                    anot("https://www.tst.jus.br/n1?utm_source=openai", "TST garante estabilidade à gestante"),
                    anot("https://www.gov.br/inss/n2?utm_source=openai", "INSS muda perícia"),
                ],
            }]},
        ]
    }


@pytest.mark.anyio
async def test_cada_citacao_vira_uma_noticia_e_link_sem_citacao_fica_de_fora():
    pedidos = []

    def responder(request):
        pedidos.append(json.loads(request.content))
        return httpx.Response(200, json=_resposta())

    fonte = OpenAINoticias(api_key="k", model="gpt-4.1-mini", transport=httpx.MockTransport(responder))
    noticias = await fonte.buscar("gestante estabilidade", 7)

    assert [n.url for n in noticias] == ["https://www.tst.jus.br/n1", "https://www.gov.br/inss/n2"]
    assert noticias[0].titulo == "TST garante estabilidade à gestante"
    assert noticias[0].fonte == "tst.jus.br"
    assert "estabilidade à gestante" in noticias[0].trecho
    assert pedidos[0]["tools"][0]["type"] == "web_search"
    assert pedidos[0]["tools"][0]["user_location"]["country"] == "BR"
    assert "gestante estabilidade" in pedidos[0]["input"]


@pytest.mark.anyio
async def test_respeita_o_limite_de_buscas_por_ronda():
    chamadas = []

    def responder(request):
        chamadas.append(1)
        return httpx.Response(200, json={"output": []})

    fonte = OpenAINoticias(api_key="k", model="m", transport=httpx.MockTransport(responder), max_buscas=2)
    for c in ["a", "b", "c", "d"]:
        await fonte.buscar(c, 7)
    assert len(chamadas) == 2


@pytest.mark.anyio
async def test_materia_antiga_pela_data_do_titulo_fica_de_fora():
    texto = "- Reajuste do INSS (folha) e nada novo."
    url = "https://folha.uol.com.br/a"
    resposta = {"output": [{"type": "message", "content": [{"type": "output_text", "text": texto, "annotations": [
        {"type": "url_citation", "url": url, "title": "Tabela INSS 2026 - 12/01/2026 - Economia",
         "start_index": 2, "end_index": 20},
    ]}]}]}
    transporte = httpx.MockTransport(lambda r: httpx.Response(200, json=resposta))
    assert await OpenAINoticias(api_key="k", model="m", transport=transporte).buscar("INSS", 7) == []


@pytest.mark.anyio
async def test_modo_amplo_pede_guias_estudos_e_tendencias_alem_de_noticia():
    """Pedido sob encomenda (04/12/2026): assunto que não é notícia também precisa de material."""
    enviados = []

    def responder(request):
        enviados.append(json.loads(request.content)["input"])
        return httpx.Response(200, json=_resposta())

    t = httpx.MockTransport(responder)
    await OpenAINoticias(api_key="k", model="m", transport=t, amplo=True).buscar("pacote estético para casal", 365)
    await OpenAINoticias(api_key="k", model="m", transport=t).buscar("INSS", 30)
    assert "tendência" in enviados[0] and "guia" in enviados[0] and "fontes oficiais" not in enviados[0]
    assert "tendência" not in enviados[1] and "fontes oficiais" in enviados[1].lower()
