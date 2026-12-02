"""Painel da tela Desempenho: séries de 90 dias e o detalhe de cada canal, montados por `consolidar`."""
from datetime import date, datetime, timedelta, timezone

from app.services.desempenho import consolidar

HOJE = date(2026, 12, 1)  # terça-feira


def _dias(n, valor):
    return [{"data": (HOJE - timedelta(days=n - 1 - k)).isoformat(), **valor(k)} for k in range(n)]


PAINEL = {
    "analytics": {
        "serie": _dias(3, lambda k: {"sessoes": 10 + k, "usuarios": 8, "conversoes": 0}),
        "totais_30d": {"sessoes": 568, "usuarios": 495}, "totais_30d_anterior": {"sessoes": 247, "usuarios": 222},
        "paginas": [{"caminho": "/blog/a.html", "secao": "blog", "visualizacoes": 136},
                    {"caminho": "/", "secao": "site", "visualizacoes": 73}, {"caminho": "/x", "secao": "site", "visualizacoes": 0}],
        "por_secao": {"blog": 482, "site": 100, "lp": 9},
        "origens": [{"origem": "google", "meio": "organic", "sessoes": 304}],
        "ia": {"total_90d": 8, "por_fonte": [{"fonte": "chatgpt.com", "sessoes": 4}, {"fonte": "gemini.google.com", "sessoes": 2},
                                              {"fonte": "gemini", "sessoes": 1}]},
        "contatos": {"total_30d": 3, "por_tipo": {"whatsapp": 2, "ligacao": 0, "formulario": 1},
                     "por_pagina": [{"caminho": "/", "whatsapp": 1, "ligacao": 0, "formulario": 0},
                                    {"caminho": "/index.html", "whatsapp": 1, "ligacao": 0, "formulario": 0},
                                    {"caminho": "/lp/e.html", "whatsapp": 0, "ligacao": 0, "formulario": 1}]},
        "linkedin": {"sessoes_90d": 4, "contatos_90d": 0, "por_pagina": []},
    },
    "search_console": {
        "serie": _dias(3, lambda k: {"cliques": k, "impressoes": 100 * k, "posicao": 7.0 - k}),
        "totais_28d": {"cliques": 232, "impressoes": 28567, "ctr": 0.81, "posicao": 6.7},
        "totais_28d_anterior": {"cliques": 80, "impressoes": 6929, "ctr": 1.15, "posicao": 7.7},
        "consultas": [{"termo": "topo", "cliques": 2, "impressoes": 30, "ctr": 6.7, "posicao": 2.0},
                      {"termo": "decimo terceiro gestante", "cliques": 0, "impressoes": 297, "ctr": 0.0, "posicao": 7.3},
                      {"termo": "longe", "cliques": 0, "impressoes": 500, "ctr": 0.0, "posicao": 30.0}],
        "paginas": [{"pagina": "https://site.com.br/blog/a.html", "cliques": 81, "impressoes": 13798, "ctr": 0.59, "posicao": 5.8}],
    },
    "desempenho": {
        "serie": _dias(14, lambda k: {"buscas": 2, "maps": 1, "rotas": 1, "ligacoes": 0, "cliques_site": 0}),
        "totais_30d": {"buscas": 50, "maps": 27, "ligacoes": 0, "rotas": 32, "cliques_site": 0, "conversas": 0},
        "totais_30d_anterior": {"buscas": 60, "maps": 32, "ligacoes": 1, "rotas": 35, "cliques_site": 0, "conversas": 0},
    },
    "avaliacoes": {"media": 4.5, "total": 2, "sem_resposta": 1, "lista": [
        {"nota": 5, "criada_em": "2025-11-05T22:11:06Z", "resposta": "Obrigada"},
        {"nota": 4, "criada_em": "2025-08-04T12:00:00Z", "resposta": None}]},
    "posts": {"total": 3, "ultimo_em": "2026-11-30T13:00:07Z", "ultimos_30d": 2,
              "lista": [{"criado_em": "2026-11-30T13:00:07Z"}, {"criado_em": "2026-11-26T13:00:00Z"}, {"criado_em": "2026-08-01T13:00:00Z"}]},
    "midia": {"total": 4, "fotos": 4, "videos": 0, "ultima_em": "2026-08-05T19:27:39Z"},
}

ANALISE = {
    "resumo": {"texto": "", "kpis": [{"chave": "seguidores", "valor": 424}, {"chave": "alcance_30d", "valor": 1604}]},
    "alcance_diario": {"serie": [{"data": (HOJE - timedelta(days=59 - k)).isoformat(), "valor": 2 if k < 30 else 1} for k in range(60)]},
    "formatos": {"itens": [{"formato": "Reels", "posts": 54}]}, "volume_mensal": {"itens": [{"rotulo": f"m{k}"} for k in range(15)]},
    "horarios": {"itens": []}, "dias_semana": {"itens": []}, "areas": {"itens": []},
    "publico": {"genero": [], "idade": [], "cidades": []},
    "ranking": {"alcance": [{"data": "2026-10-28", "formato": "Carrossel", "legenda": "🗳️ Demitido?\nresto", "permalink": "https://ig/1",
                             "alcance": 3654, "compartilhamentos": 73, "salvamentos": 14, "seguidores_ganhos": 7}]},
    "recomendacoes": ["Mais Reels."],
}


def _fontes(**extra):
    base = {
        "painel_google": PAINEL, "analise_instagram": ANALISE,
        "instagram_posts_90d": [{"publicado_em": "2026-11-07T23:38:00", "formato": "Reels", "alcance": 841, "legenda": "23h38\nresto",
                                 "permalink": "https://ig/2"}],
        "linkedin_conexao": {"dias_para_vencer": 20},
        "linkedin_posts": [
            {"status": "publicado", "publicar_em": datetime(2026, 11, 24, 11, tzinfo=timezone.utc), "texto": "A", "erro": None},
            {"status": "aprovado", "publicar_em": datetime(2026, 11, 12, 11, tzinfo=timezone.utc), "texto": "Preso\nx", "erro": "Aguardando o artigo"},
            {"status": "aprovado", "publicar_em": datetime(2026, 12, 3, 11, tzinfo=timezone.utc), "texto": "Próximo\nx", "erro": None},
        ],
        "blog_posts": [(date(2026, 11, 25), "publicado", "Artigo velho"), (date(2026, 12, 3), "pronto", "HIV no trabalho")],
        "tiktok": {"conectado": True, "ultimos": [], "fila": [{"data": "2026-12-02"}, {"data": "2026-12-09"}, {"data": "2026-12-10"}],
                   "no_rascunho": [{"titulo": "Reels: Gestante", "em": "2026-10-25T10:00:00+00:00"}, {"titulo": "Novo", "em": "2026-11-26T10:00:00+00:00"}],
                   "producao": [{"status": "para_gravar"}, {"status": "para_editar"}, {"status": "para_editar"}]},
    }
    return {**base, **extra}


def test_series_de_90_dias_vem_do_que_ja_foi_coletado():
    p = consolidar(_fontes(), HOJE)["painel"]
    s = p["series"]
    assert s["visitas"] == [["2026-11-29", 10], ["2026-11-30", 11], ["2026-12-01", 12]]
    assert s["aparicoes"][-1] == ["2026-12-01", 200] and s["posicao"][-1] == ["2026-12-01", 5.0]
    assert s["perfil"][0] == [(HOJE - timedelta(days=13)).isoformat(), 3]
    assert s["alcance"][0][1] == 2 and len(s["alcance"]) == 60


def test_site_junta_paginas_e_fontes_repetidas():
    site = consolidar(_fontes(), HOJE)["painel"]["site"]
    assert site["visitas"] == [568, 247] and site["pessoas"] == [495, 222]
    assert site["ia"]["por_fonte"] == [["ChatGPT", 4], ["Gemini", 3]]
    assert site["contatos"]["por_pagina"][0] == {"caminho": "/", "whatsapp": 2, "formulario": 0, "ligacao": 0}
    assert site["paginas"] == [["/blog/a.html", 136], ["/", 73]]


def test_busca_separa_faixas_de_posicao_e_acha_oportunidades():
    b = consolidar(_fontes(), HOJE)["painel"]["busca"]
    assert b["cliques"] == [232, 80] and b["posicao"] == [6.7, 7.7]
    faixas = {f["rotulo"]: f for f in b["faixas"]}
    assert faixas["Topo (1 a 3)"]["buscas"] == 1 and faixas["Mais longe (21+)"]["aparicoes"] == 500
    assert [q["termo"] for q in b["oportunidades"]] == ["decimo terceiro gestante"]
    assert b["paginas"][0] == {"pagina": "/blog/a.html", "cliques": 81, "aparicoes": 13798, "posicao": 5.8}
    assert b["buscas_identificadas"] == 3 and b["aparicoes_identificadas"] == 827


def test_perfil_soma_semanas_e_conta_avaliacoes():
    p = consolidar(_fontes(), HOJE)["painel"]["perfil"]
    assert p["visualizacoes"] == [77, 92] and p["rotas"] == [32, 35]
    assert [s["busca"] for s in p["semanas"]] == [14, 14] and p["semanas"][-1]["maps"] == 7
    assert p["avaliacoes"]["notas"] == {"5": 1, "4": 1, "3": 0, "2": 0, "1": 0}
    assert p["avaliacoes"]["ultima_em"] == "2025-11-05" and p["avaliacoes"]["respondidas"] == 1
    assert p["posts"]["ultimo_em"] == "2026-11-30" and sum(s["publicados"] for s in p["posts"]["semanas"]) == 2
    assert p["midia"]["ultima_em"] == "2026-08-05"


def test_instagram_compara_alcance_diario_e_limpa_legendas():
    ig = consolidar(_fontes(), HOJE)["painel"]["instagram"]
    assert ig["kpis"]["seguidores"] == 424
    assert ig["alcance_diario"] == [30, 60]  # soma dos últimos 30 dias contra os 30 anteriores
    assert ig["posts"] == [{"data": "2026-11-07", "formato": "Reels", "alcance": 841, "legenda": "23h38", "link": "https://ig/2"}]
    assert ig["melhores"][0]["legenda"] == "Demitido?" and len(ig["volume"]) == 12


def test_linkedin_e_blog_contam_por_semana_e_separam_o_que_esta_preso():
    p = consolidar(_fontes(), HOJE)["painel"]
    li = p["linkedin"]
    atual = next(s for s in li["semanas"] if s["atual"])
    assert atual["inicio"] == "2026-11-30" and atual["agendados"] == 1
    assert sum(s["publicados"] for s in li["semanas"]) == 1
    assert li["presos"] == [["2026-11-12", "Preso"]] and li["proximos"] == [["2026-12-03", "Próximo"]]
    assert li["agendados"] == 2 and li["vence_em"] == 20
    blog = p["blog"]
    assert sum(s["publicados"] for s in blog["semanas"]) == 1 and blog["proximos"] == [["2026-12-03", "HIV no trabalho"]]
    assert blog["mais_lidos"] == [["/blog/a.html", 136]]


def test_tiktok_mostra_etapas_fila_por_semana_e_rascunhos_parados():
    t = consolidar(_fontes(), HOJE)["painel"]["tiktok"]
    assert (t["para_gravar"], t["para_editar"], t["na_fila"], t["nos_rascunhos"], t["publicados"]) == (1, 2, 3, 2, 0)
    assert [s["agendados"] for s in t["fila_semanas"][:2]] == [1, 2]
    assert t["parados"] == [["Gestante", 37], ["Novo", 5]]


def test_sem_nenhum_dado_o_painel_vem_vazio_sem_quebrar():
    p = consolidar({}, HOJE)["painel"]
    assert p["series"]["visitas"] == [] and p["busca"]["faixas"][0]["buscas"] == 0
    assert p["perfil"]["avaliacoes"]["ultima_em"] is None and p["tiktok"]["parados"] == []
    assert p["instagram"]["alcance_diario"] == [0, 0]


def test_melhores_posts_levam_o_id_para_buscar_a_capa():
    analise = {**ANALISE, "ranking": {"alcance": [{**ANALISE["ranking"]["alcance"][0], "media_id": "179"}]}}
    ig = consolidar(_fontes(analise_instagram=analise), HOJE)["painel"]["instagram"]
    assert ig["melhores"][0]["id"] == "179"


class _LeitorCapas:
    async def capa(self, media_id):
        if media_id == "quebrado":
            raise RuntimeError("Instagram fora do ar")
        return f"https://cdn/{media_id}.jpg"


async def test_capas_vem_do_instagram_e_falha_vira_vazio():
    from app.services.desempenho import capas_dos_posts
    assert await capas_dos_posts(_LeitorCapas(), ["1", "quebrado", "2"]) == {
        "1": "https://cdn/1.jpg", "quebrado": None, "2": "https://cdn/2.jpg"}
    assert await capas_dos_posts(None, ["1"]) == {"1": None}
