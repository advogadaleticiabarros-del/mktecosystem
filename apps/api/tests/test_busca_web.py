"""Busca na web com reserva (04/12/2026): Tavily primeiro; se falhar, a pesquisa web da OpenAI responde no mesmo
formato. Limite do plano (432) pausa o Tavily por umas horas para não gastar tempo batendo na porta fechada."""
import json

import httpx
import pytest

from app.integrations.search.busca_web import BuscaComReserva, OpenAIBuscaWeb


class Fonte:
    def __init__(self, nome, erro=None, resultados=None):
        self.nome, self.erro, self.chamadas = nome, erro, []
        self.resultados = resultados if resultados is not None else [{"title": nome, "url": f"https://{nome}.br/x",
                                                                      "content": "dado"}]

    async def search(self, query, max_results=5, topic="general", days=None, include_domains=None):
        self.chamadas.append({"query": query, "include_domains": include_domains})
        if self.erro:
            raise self.erro
        return self.resultados


def _erro_http(status):
    req = httpx.Request("POST", "https://api.tavily.com/search")
    return httpx.HTTPStatusError("x", request=req, response=httpx.Response(status, request=req))


@pytest.mark.anyio
async def test_principal_responde_e_a_reserva_nem_e_chamada():
    tavily, openai = Fonte("tavily"), Fonte("openai")
    r = await BuscaComReserva(tavily, openai, chave="t1").search("férias", include_domains=["gov.br"])
    assert r[0]["title"] == "tavily" and openai.chamadas == []


@pytest.mark.anyio
async def test_falha_do_principal_cai_na_reserva_com_os_mesmos_parametros():
    tavily, openai = Fonte("tavily", erro=RuntimeError("fora do ar")), Fonte("openai")
    r = await BuscaComReserva(tavily, openai, chave="t2").search("férias", max_results=6, include_domains=["gov.br"])
    assert r[0]["title"] == "openai"
    assert openai.chamadas == [{"query": "férias", "include_domains": ["gov.br"]}]


@pytest.mark.anyio
async def test_limite_do_plano_pausa_o_principal():
    tavily, openai = Fonte("tavily", erro=_erro_http(432)), Fonte("openai")
    busca = BuscaComReserva(tavily, openai, chave="t3")
    await busca.search("a")
    await BuscaComReserva(tavily, openai, chave="t3").search("b")  # outra instância, mesma conta: segue pausado
    assert len(tavily.chamadas) == 1 and len(openai.chamadas) == 2


@pytest.mark.anyio
async def test_falha_comum_nao_pausa():
    tavily, openai = Fonte("tavily", erro=RuntimeError("timeout")), Fonte("openai")
    await BuscaComReserva(tavily, openai, chave="t4").search("a")
    await BuscaComReserva(tavily, openai, chave="t4").search("b")
    assert len(tavily.chamadas) == 2


TEXTO = ("O aviso de férias deve ser dado com 30 dias de antecedência (CLT, art. 135) e o pagamento sai até 2 dias "
         "antes ([planalto.gov.br](https://www.planalto.gov.br/clt?utm_source=openai)).\n\n"
         "Férias podem ser divididas em até 3 períodos ([gov.br](https://www.gov.br/trabalho/ferias)).")


def _resposta():
    def anot(url, titulo):
        i = TEXTO.index(url)
        return {"type": "url_citation", "url": url, "title": titulo, "start_index": i - 18, "end_index": i + len(url)}
    return {"output": [{"type": "message", "content": [{"type": "output_text", "text": TEXTO, "annotations": [
        anot("https://www.planalto.gov.br/clt?utm_source=openai", "CLT"),
        anot("https://www.gov.br/trabalho/ferias", "Férias - gov.br")]}]}]}


@pytest.mark.anyio
async def test_openai_devolve_paginas_citadas_no_formato_do_tavily():
    enviados = []

    def responder(request):
        enviados.append(json.loads(request.content))
        return httpx.Response(200, json=_resposta())

    busca = OpenAIBuscaWeb("k", "m", transport=httpx.MockTransport(responder))
    r = await busca.search("aviso de férias prazo", include_domains=["planalto.gov.br", "gov.br"])
    assert [x["url"] for x in r] == ["https://www.planalto.gov.br/clt", "https://www.gov.br/trabalho/ferias"]
    assert "30 dias" in r[0]["content"] and "art. 135" in r[0]["content"] and r[1]["title"] == "Férias - gov.br"
    assert enviados[0]["tools"][0]["filters"] == {"allowed_domains": ["planalto.gov.br", "gov.br"]}
    assert "aviso de férias prazo" in enviados[0]["input"]


@pytest.mark.anyio
async def test_openai_recusa_o_filtro_de_sites_e_busca_sem_ele():
    enviados = []

    def responder(request):
        corpo = json.loads(request.content)
        enviados.append(corpo)
        if "filters" in corpo["tools"][0]:
            return httpx.Response(400, json={"error": {"message": "filters not supported"}})
        return httpx.Response(200, json=_resposta())

    r = await OpenAIBuscaWeb("k", "m", transport=httpx.MockTransport(responder)).search("x", include_domains=["gov.br"])
    assert len(enviados) == 2 and "gov.br" in enviados[1]["input"] and len(r) == 2


@pytest.mark.anyio
async def test_noticias_gratis_no_formato_da_busca_para_a_verificacao():
    """04/12/2026: a verificação de atualidade procura notícia de mudança; o Google Notícias faz isso sem gastar."""
    from datetime import datetime, timezone

    from app.integrations.noticias.base import Noticia
    from app.integrations.search.busca_web import BuscaNoticiasGratis

    class Google:
        def __init__(self):
            self.pedidos = []

        async def buscar(self, consulta, dias):
            self.pedidos.append((consulta, dias))
            return [Noticia(titulo="STF muda regra", url="https://g1.globo.com/a", fonte="g1",
                            trecho="Decisão de ontem", publicado_em=datetime(2026, 12, 3, tzinfo=timezone.utc))]

    g = Google()
    r = await BuscaNoticiasGratis(g, dias=60).search("revisão da vida toda Previdenciário")
    assert g.pedidos == [("revisão da vida toda Previdenciário", 60)]
    assert r == [{"title": "STF muda regra", "url": "https://g1.globo.com/a", "content": "g1, 03/12/2026: Decisão de ontem"}]
