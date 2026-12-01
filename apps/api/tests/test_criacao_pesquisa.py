"""Pesquisa da Criação: várias buscas focadas, fontes oficiais primeiro, fatos concretos com fonte."""
from datetime import datetime, timezone

import pytest

from app.criacao.pesquisa import Pesquisadora, consultas
from app.integrations.noticias.base import Noticia

FATOS_IA = {
    "resumo": "A gestante tem estabilidade da confirmação da gravidez até 5 meses após o parto.",
    "fatos": [{"fato": "Estabilidade vai até 5 meses após o parto.", "fonte": 1},
              {"fato": "Vale no contrato de experiência (Súmula 244, III, do TST).", "fonte": 2},
              {"fato": "A empresa não saber da gravidez não tira o direito.", "fonte": 2},
              {"fato": "Pedido de demissão da gestante só vale com assistência do sindicato (CLT, art. 500).",
               "fonte": 1}],
    "base_legal": [{"lei": "ADCT, art. 10, II, b", "o_que_diz": "estabilidade da gestante"}],
    "jurisprudencia": [{"referencia": "TST, Súmula 244", "o_que_decide": "vale no contrato por prazo determinado",
                        "fonte": 2}],
    "novidades": [],
    "mitos": [{"mito": "Só tem estabilidade quem avisou o patrão.", "verdade": "O que conta é a gravidez existir."}],
    "situacoes": ["Descobriu a gravidez no aviso prévio."],
    "perguntas": ["Fui demitida e descobri que estava grávida, e agora?"],
    "pontos": ["Gravidez descoberta no aviso prévio ainda garante estabilidade"],
    "cuidados": [],
}


class WebFalsa:
    def __init__(self, falhar: bool = False) -> None:
        self.chamadas: list[dict] = []
        self.falhar = falhar

    async def search(self, query, max_results=5, topic="general", days=None, include_domains=None):
        self.chamadas.append({"query": query, "include_domains": include_domains})
        if self.falhar:
            raise RuntimeError("432 limite do plano")
        if include_domains:
            return [{"title": "ADCT", "url": "https://www.planalto.gov.br/adct", "content": "Art. 10, II, b ..."}]
        return [{"title": "Súmula 244", "url": "https://www.tst.jus.br/sumula-244", "content": "Gestante..."},
                {"title": "ADCT", "url": "https://www.planalto.gov.br/adct", "content": "repetida"},
                {"title": "Blog", "url": "https://blog.exemplo.com/gestante", "content": "Dicas gerais"}]


class NoticiasFalsas:
    async def buscar(self, consulta, dias):
        return [Noticia(titulo="TST decide sobre gestante temporária", url="https://g1.globo.com/x", fonte="g1",
                        trecho="Decisão de novembro", publicado_em=datetime(2026, 11, 20, tzinfo=timezone.utc))]


class IAFalsa:
    def __init__(self, resposta: dict) -> None:
        self.resposta = resposta
        self.prompts: list[str] = []

    async def generate_json(self, prompt: str) -> dict:
        self.prompts.append(prompt)
        return self.resposta


def test_consultas_cobrem_lei_jurisprudencia_e_duvidas_reais():
    qs = consultas("estabilidade da gestante", "Direito Trabalhista")
    textos = " | ".join(q.texto for q in qs)
    assert "estabilidade da gestante" in textos
    assert any(q.oficial for q in qs)
    assert "súmula" in textos.lower() and "posso" in textos.lower()


@pytest.mark.anyio
async def test_pesquisa_junta_fontes_oficiais_primeiro_sem_repetir():
    ia = IAFalsa(FATOS_IA)
    web = WebFalsa()
    r = await Pesquisadora(ia, web, NoticiasFalsas()).pesquisar("estabilidade da gestante", "Direito Trabalhista")

    urls = [f["url"] for f in r["fontes"]]
    assert len(urls) == len(set(urls))
    assert urls[0].startswith("https://www.planalto.gov.br") and r["fontes"][0]["oficial"]
    assert "https://g1.globo.com/x" in urls and any(f.get("data") == "20/11/2026" for f in r["fontes"])
    assert any(c["include_domains"] for c in web.chamadas)
    # A IA recebe as fontes numeradas e a regra contra texto genérico.
    assert "[1]" in ia.prompts[0] and "genéric" in ia.prompts[0]


@pytest.mark.anyio
async def test_pesquisa_devolve_fatos_com_link_e_campos_antigos():
    r = await Pesquisadora(IAFalsa(FATOS_IA), WebFalsa(), NoticiasFalsas()).pesquisar("gestante", "Trabalhista")
    assert r["resumo"] and r["base_legal"] and r["pontos"]  # o que o painel e o MCP já usam
    assert r["fatos"][0]["url"].startswith("https://")  # número da fonte vira link
    assert r["mitos"][0]["verdade"] and r["perguntas"] and r["jurisprudencia"]
    assert r["profundidade"]["nivel"] == "boa"
    assert r["aviso"] == ""


@pytest.mark.anyio
async def test_pesquisa_rasa_avisa_e_sugere_recorte():
    rasa = {"resumo": "É importante conhecer seus direitos.", "fatos": [{"fato": "Procure orientação.", "fonte": 0}],
            "pontos": [], "perguntas": ["Posso ser demitida grávida?"]}
    r = await Pesquisadora(IAFalsa(rasa), WebFalsa(falhar=True), None).pesquisar("direitos", "Trabalhista")
    assert r["profundidade"]["nivel"] == "rasa"
    assert "falhou" in r["aviso"] and "rasa" in r["aviso"].lower()
    assert "Posso ser demitida grávida?" in r["aviso"]  # sugere um assunto mais específico


def test_area_constitucional_busca_no_stf_e_na_constituicao():
    qs = consultas("liberdade de expressão nas redes", "Direito Constitucional")
    textos = " | ".join(q.texto for q in qs)
    assert "Constituição artigo" in qs[0].texto and qs[0].oficial
    assert "STF" in textos and "repercussão geral" in textos and "TST" not in textos


def test_area_constitucional_e_reconhecida_no_jornalista_e_na_analise():
    from app.services.analise_instagram import _AREAS
    from app.services.jornalista import _area, _consultas

    assert _area("Direito Constitucional") == "Constitucional"
    assert any("STF" in c for c in _consultas([], None))
    assert any(nome == "Constitucional" for nome, _ in _AREAS)
