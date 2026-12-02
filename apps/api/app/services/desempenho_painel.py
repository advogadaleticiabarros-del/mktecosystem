"""Painel visual da tela Desempenho (pedido da Jessica, 02/12/2026: "mais visual, KPI de fato, de todos os canais").

Interface: `montar_painel(fontes, hoje) -> dict`, função pura chamada por `desempenho.consolidar`. Recebe as mesmas
`fontes` (mais `instagram_posts_90d` e `blog_posts`) e devolve números prontos para desenhar:
- `series`: listas [data, valor] de 90 dias (visitas, cliques, aparições, posição, alcance do Instagram, Perfil).
- um bloco por canal (`site`, `busca`, `perfil`, `instagram`, `linkedin`, `tiktok`, `blog`), com pares
  [atual, anterior] para comparar, rankings já ordenados e contagens por semana.

Semanas começam na segunda; `atual` marca a semana de `hoje`. Nada aqui chama API externa.
"""
import re
from collections import Counter
from datetime import date, datetime, timedelta

FAIXAS = [("Topo (1 a 3)", 0, 3.5), ("Primeira página (4 a 10)", 3.5, 10.5),
          ("Segunda página (11 a 20)", 10.5, 20.5), ("Mais longe (21+)", 20.5, 10_000)]
NOMES_IA = {"chatgpt.com": "ChatGPT", "chat.openai.com": "ChatGPT", "gemini.google.com": "Gemini", "gemini": "Gemini",
            "perplexity.ai": "Perplexity", "copilot.microsoft.com": "Copilot", "claude.ai": "Claude"}


def _dia(v) -> date | None:
    if v is None or v == "":
        return None
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, date):
        return v
    return date.fromisoformat(str(v)[:10])


def _semanas(passado: list[date], futuro: list[date], hoje: date, antes: int, depois: int) -> list[dict]:
    base = hoje - timedelta(days=hoje.weekday())
    out = []
    for k in range(-antes, depois + 1):
        ini = base + timedelta(weeks=k)
        dentro = lambda ds: sum(1 for d in ds if ini <= d < ini + timedelta(days=7))  # noqa: E731
        out.append({"inicio": ini.isoformat(), "publicados": dentro(passado), "agendados": dentro(futuro), "atual": k == 0})
    return out


def _primeira_linha(texto: str | None) -> str:
    """Primeira linha da legenda, sem emoji ou símbolo no começo."""
    return re.sub(r"^[^\w\"“'(]+", "", (texto or "").strip().split("\n")[0]).strip()


def _par(atual: dict, anterior: dict, chave: str):
    return [atual.get(chave, 0), anterior.get(chave)]


def _series(painel: dict, analise: dict) -> dict:
    ga = (painel.get("analytics") or {}).get("serie") or []
    sc = (painel.get("search_console") or {}).get("serie") or []
    gbp = (painel.get("desempenho") or {}).get("serie") or []
    ig = ((analise.get("alcance_diario") or {}).get("serie")) or []
    return {
        "visitas": [[x["data"], x.get("sessoes", 0)] for x in ga],
        "cliques": [[x["data"], x.get("cliques", 0)] for x in sc],
        "aparicoes": [[x["data"], x.get("impressoes", 0)] for x in sc],
        "posicao": [[x["data"], x.get("posicao")] for x in sc if x.get("posicao")],
        "alcance": [[x["data"], x.get("valor", 0)] for x in ig],
        "perfil": [[x["data"], x.get("buscas", 0) + x.get("maps", 0)] for x in gbp],
    }


def _site(painel: dict) -> dict:
    ga = painel.get("analytics") or {}
    t, a = ga.get("totais_30d") or {}, ga.get("totais_30d_anterior") or {}
    contatos = ga.get("contatos") or {}
    paginas: dict[str, dict] = {}
    for p in contatos.get("por_pagina", []):
        chave = p["caminho"].removesuffix("index.html") or "/"
        atual = paginas.setdefault(chave, {"caminho": chave, "whatsapp": 0, "formulario": 0, "ligacao": 0})
        for k in ("whatsapp", "formulario", "ligacao"):
            atual[k] += p.get(k, 0)
    fontes_ia = Counter()
    for f in (ga.get("ia") or {}).get("por_fonte", []):
        fontes_ia[NOMES_IA.get(f["fonte"], f["fonte"])] += f["sessoes"]
    return {
        "visitas": _par(t, a, "sessoes"), "pessoas": _par(t, a, "usuarios"),
        "contatos": {"total": contatos.get("total_30d", 0), "por_tipo": contatos.get("por_tipo") or {},
                     "por_pagina": sorted(paginas.values(), key=lambda p: -(p["whatsapp"] + p["formulario"] + p["ligacao"]))},
        "ia": {"total_90d": (ga.get("ia") or {}).get("total_90d", 0), "por_fonte": [[n, v] for n, v in fontes_ia.most_common()]},
        "origens": [[f"{o['origem']} / {o['meio']}", o["sessoes"]] for o in ga.get("origens", [])[:8]],
        "por_secao": ga.get("por_secao") or {},
        "paginas": [[p["caminho"], p["visualizacoes"]] for p in ga.get("paginas", []) if p.get("visualizacoes")][:10],
    }


def _busca(painel: dict) -> dict:
    sc = painel.get("search_console") or {}
    t, a = sc.get("totais_28d") or {}, sc.get("totais_28d_anterior") or {}
    cons = sc.get("consultas") or []
    faixas = [{"rotulo": r, "buscas": sum(1 for q in cons if lo <= q["posicao"] < hi),
               "aparicoes": sum(q["impressoes"] for q in cons if lo <= q["posicao"] < hi),
               "cliques": sum(q["cliques"] for q in cons if lo <= q["posicao"] < hi)} for r, lo, hi in FAIXAS]
    return {
        "cliques": _par(t, a, "cliques"), "aparicoes": _par(t, a, "impressoes"), "ctr": _par(t, a, "ctr"), "posicao": _par(t, a, "posicao"),
        "faixas": faixas, "buscas_identificadas": len(cons), "aparicoes_identificadas": sum(q["impressoes"] for q in cons),
        "mais_cliques": sorted(cons, key=lambda q: (-q["cliques"], -q["impressoes"]))[:8],
        # na primeira página, muitas aparições e quase nenhum clique: um título mais próximo da pergunta resolve
        "oportunidades": sorted([q for q in cons if q["impressoes"] >= 80 and 3.5 <= q["posicao"] <= 15 and q["ctr"] < 1.5],
                                key=lambda q: -q["impressoes"])[:6],
        "paginas": [{"pagina": "/" + p["pagina"].split("://", 1)[-1].split("/", 1)[-1] if "://" in p["pagina"] else p["pagina"],
                     "cliques": p["cliques"], "aparicoes": p["impressoes"], "posicao": p["posicao"]}
                    for p in sorted(sc.get("paginas") or [], key=lambda p: -p["cliques"])[:6]],
    }


def _perfil(painel: dict, hoje: date) -> dict:
    d = painel.get("desempenho") or {}
    t, a = d.get("totais_30d") or {}, d.get("totais_30d_anterior") or {}
    serie = d.get("serie") or []
    semanas = []
    for k in range(len(serie) // 7):
        bloco = serie[len(serie) - 7 * (k + 1): len(serie) - 7 * k]
        semanas.insert(0, {"inicio": bloco[0]["data"], "busca": sum(x.get("buscas", 0) for x in bloco),
                           "maps": sum(x.get("maps", 0) for x in bloco), "rotas": sum(x.get("rotas", 0) for x in bloco)})
    av = painel.get("avaliacoes") or {}
    lista = av.get("lista") or []
    notas = Counter(int(x["nota"]) for x in lista if x.get("nota"))
    datas = [x["criada_em"] for x in lista if x.get("criada_em")]
    posts = painel.get("posts") or {}
    midia = painel.get("midia") or {}
    return {
        "visualizacoes": [t.get("buscas", 0) + t.get("maps", 0), (a.get("buscas", 0) + a.get("maps", 0)) if a else None],
        "rotas": _par(t, a, "rotas"), "ligacoes": _par(t, a, "ligacoes"), "cliques_site": _par(t, a, "cliques_site"),
        "semanas": semanas,
        "avaliacoes": {"media": av.get("media"), "total": av.get("total", 0), "notas": {str(n): notas.get(n, 0) for n in range(5, 0, -1)},
                       "ultima_em": max(datas)[:10] if datas else None,
                       "respondidas": sum(1 for x in lista if x.get("resposta"))},
        "posts": {"total": posts.get("total", 0), "ultimos_30d": posts.get("ultimos_30d", 0),
                  "ultimo_em": (posts.get("ultimo_em") or "")[:10] or None,
                  "semanas": _semanas([_dia(x["criado_em"]) for x in posts.get("lista", []) if x.get("criado_em")], [], hoje, 12, 0)},
        "midia": {"total": midia.get("total", 0), "videos": midia.get("videos", 0), "ultima_em": (midia.get("ultima_em") or "")[:10] or None},
    }


def _instagram(analise: dict, posts: list[dict]) -> dict:
    kpis = {k["chave"]: k.get("valor") for k in ((analise.get("resumo") or {}).get("kpis") or [])}
    diario = [x.get("valor", 0) for x in ((analise.get("alcance_diario") or {}).get("serie") or [])]
    itens = lambda chave: (analise.get(chave) or {}).get("itens") or []  # noqa: E731
    return {
        "kpis": kpis, "alcance_diario": [sum(diario[-30:]), sum(diario[-60:-30])],
        "posts": [{"data": str(p["publicado_em"])[:10], "formato": p.get("formato") or "", "alcance": p.get("alcance") or 0,
                   "legenda": _primeira_linha(p.get("legenda"))[:90], "link": p.get("permalink")} for p in posts],
        "volume": itens("volume_mensal")[-12:], "formatos": itens("formatos"), "horarios": itens("horarios"),
        "dias": itens("dias_semana"), "areas": itens("areas"), "publico": analise.get("publico") or {},
        "melhores": [{**{k: r.get(k) for k in ("data", "formato", "alcance", "compartilhamentos", "seguidores_ganhos")},
                      "id": r.get("media_id"), "link": r.get("permalink"), "legenda": _primeira_linha(r.get("legenda"))[:90]}
                     for r in ((analise.get("ranking") or {}).get("alcance") or [])[:5]],
        "recomendacoes": analise.get("recomendacoes") or [],
    }


def _linkedin(posts: list[dict], conexao: dict | None, painel: dict, hoje: date) -> dict:
    vindos = (painel.get("analytics") or {}).get("linkedin") or {}
    aprovados = [p for p in posts if p["status"] == "aprovado"]
    publicados = [_dia(p["publicar_em"]) for p in posts if p["status"] == "publicado"]
    return {
        "publicados_30d": sum(1 for d in publicados if d >= hoje - timedelta(days=30)), "agendados": len(aprovados),
        "visitas_90d": vindos.get("sessoes_90d", 0), "contatos_90d": vindos.get("contatos_90d", 0),
        "vence_em": (conexao or {}).get("dias_para_vencer"), "conectado": conexao is not None,
        "semanas": _semanas(publicados, [_dia(p["publicar_em"]) for p in aprovados if _dia(p["publicar_em"]) >= hoje], hoje, 12, 8),
        "presos": [[_dia(p["publicar_em"]).isoformat(), _primeira_linha(p["texto"])[:110]]
                   for p in sorted(aprovados, key=lambda p: p["publicar_em"]) if _dia(p["publicar_em"]) < hoje],
        "proximos": [[_dia(p["publicar_em"]).isoformat(), _primeira_linha(p["texto"])[:110]]
                     for p in sorted(aprovados, key=lambda p: p["publicar_em"]) if _dia(p["publicar_em"]) >= hoje][:5],
    }


def _tiktok(sit: dict, hoje: date) -> dict:
    etapas = Counter(p.get("status") for p in sit.get("producao", []))
    parados = sorted([((r.get("titulo") or "").removeprefix("Reels: ").removeprefix("Reels ").strip(), (hoje - _dia(r["em"])).days)
                      for r in sit.get("no_rascunho", []) if r.get("em")], key=lambda x: -x[1])
    return {
        "conectado": bool(sit.get("conectado")),
        "para_gravar": etapas.get("para_gravar", 0), "para_editar": etapas.get("para_editar", 0),
        "na_fila": len(sit.get("fila", [])), "nos_rascunhos": len(sit.get("no_rascunho", [])),
        "publicados": sum(1 for e in sit.get("ultimos", []) if e.get("status") == "publicado"),
        "fila_semanas": _semanas([], [_dia(f["data"]) for f in sit.get("fila", []) if f.get("data")], hoje, 0, 12),
        "parados": [list(p) for p in parados],
    }


def _blog(posts: list[tuple], painel: dict, hoje: date) -> dict:
    paginas = [p for p in (painel.get("analytics") or {}).get("paginas", []) if p.get("secao") == "blog"
               and p["caminho"].rstrip("/") not in ("/blog", "/blog/index.html") and p.get("visualizacoes")]
    publicados = [d for d, st, _ in posts if st == "publicado" and d <= hoje]
    futuros = [(d, t) for d, st, t in posts if st != "publicado" and d >= hoje]
    return {
        "publicados_30d": sum(1 for d in publicados if d >= hoje - timedelta(days=30)), "agendados": len(futuros),
        "semanas": _semanas(publicados, [d for d, _ in futuros], hoje, 12, 8),
        "proximos": [[d.isoformat(), t] for d, t in sorted(futuros)[:6]],
        "mais_lidos": [[p["caminho"], p["visualizacoes"]] for p in paginas[:8]],
    }


def montar_painel(fontes: dict, hoje: date) -> dict:
    painel = fontes.get("painel_google") or {}
    analise = fontes.get("analise_instagram") or {}
    return {
        "series": _series(painel, analise),
        "site": _site(painel),
        "busca": _busca(painel),
        "perfil": _perfil(painel, hoje),
        "instagram": _instagram(analise, fontes.get("instagram_posts_90d") or []),
        "linkedin": _linkedin(fontes.get("linkedin_posts") or [], fontes.get("linkedin_conexao"), painel, hoje),
        "tiktok": _tiktok(fontes.get("tiktok") or {}, hoje),
        "blog": _blog(fontes.get("blog_posts") or [], painel, hoje),
    }
