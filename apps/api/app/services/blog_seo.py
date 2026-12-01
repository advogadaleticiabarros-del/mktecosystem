"""SEO dos artigos do blog (plano docs/SEO_PLANO_GOOGLE_IA.md, 10/10/2026).

Uma interface pequena para o publicador:
- `cards_do_indice(html)`: os artigos já publicados, lidos do índice do blog;
- `escolher_relacionados(cards, slug, categoria_slug)`: 3 artigos para o "Continue lendo";
- `aplicar_seo(html, slug, relacionados, data_iso)`: schema completo (BlogPosting com autora e OAB,
  BreadcrumbList e FAQPage a partir de "Perguntas frequentes") e o bloco "Continue lendo";
- `capa_para_jpg(bytes)`: capa leve (JPG até 1200 px) no lugar do PNG de ~1 MB.
"""
import html as html_lib
import io
import json
import re
import unicodedata

from PIL import Image

SITE = "https://advogadaleticiabarros.com.br"
# Mesmo @id e mesmas redes do Person em sobre.html: o Google junta tudo numa entidade só (painel de informações).
ID_DRA = f"{SITE}/sobre.html#leticia-barros"
REDES_DRA = ["https://www.instagram.com/adv.leticiabarros2/", "https://www.linkedin.com/in/leticia-barros-996699158/",
             "https://www.facebook.com/profile.php?id=61576777010109"]
NOMES_AREA = {"trabalhista": "Trabalhista", "familia": "Família", "previdenciario": "Previdenciário", "consumidor": "Consumidor",
              "constitucional": "Constitucional"}

CSS_RELACIONADOS = """
        .related-posts { padding: 80px 0; }
        .related-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px; margin-top: 40px; }
        .related-card { background: var(--fundo-alt); border: 1px solid rgba(201,169,98,0.08); border-radius: var(--radius-md);
            padding: 24px 22px; text-decoration: none; color: inherit; transition: all 0.3s ease; display: block; }
        .related-card:hover { transform: translateY(-4px); border-color: rgba(201,169,98,0.3); }
        .related-card .cat { font-size: 0.72rem; font-weight: 600; letter-spacing: 1.5px; color: var(--dourado);
            text-transform: uppercase; display: block; margin-bottom: 10px; }
        .related-card h4 { font-family: 'Playfair Display', serif; font-size: 1.1rem; line-height: 1.35; color: var(--texto-claro); }
        @media (max-width: 1024px) { .related-grid { grid-template-columns: repeat(2, 1fr); } }
        @media (max-width: 640px) { .related-grid { grid-template-columns: 1fr; } }
"""


def _texto(fragmento: str) -> str:
    return re.sub(r"\s+", " ", html_lib.unescape(re.sub(r"<[^>]+>", " ", fragmento))).strip()


def cards_do_indice(indice_html: str) -> list[dict]:
    cards = []
    for m in re.finditer(r'<a\b([^>]*class="blog-card"[^>]*)>(.*?)</a>', indice_html, re.S):
        atributos, corpo = m.group(1), m.group(2)
        href = re.search(r'href="([^"]+)\.html"', atributos)
        cat = re.search(r'data-cat="([^"]+)"', atributos)
        titulo = re.search(r"<h3[^>]*>(.*?)</h3>", corpo, re.S)
        if href and titulo:
            cards.append({"slug": href.group(1), "cat": cat.group(1) if cat else "", "titulo": _texto(titulo.group(1))})
    return cards


_PALAVRAS_VAZIAS = {"como", "para", "que", "com", "sem", "por", "uma", "dos", "das", "nao", "pode", "quem", "qual",
                    "quando", "fazer", "direito", "direitos", "tenho", "voce", "sua", "seu", "lei", "nova", "2026", "2027",
                    # verbos e palavras que aparecem em quase todo título e puxariam artigo sem relação
                    "provar", "calcular", "consultar", "pedir", "saber", "funciona", "muda", "mudou", "comeca", "vale",
                    "regra", "prazo", "empresa", "trabalho", "trabalhador", "clt", "stf", "tst", "verdade",
                    "paga", "pagar", "dia", "mes", "ano", "valor", "artigo", "guia", "completo",
                    "quanto", "tempo", "custa", "leva", "brasil", "posso", "seus", "suas", "tem", "ser", "estava",
                    "conheca", "essenciai", "mesmo", "agora", "entenda", "veja", "dias", "jogo"}


def _termos(texto: str) -> set[str]:
    """Palavras de assunto de um slug ou título, sem acento e sem plural simples ("horas" e "hora" casam)."""
    sem_acento = unicodedata.normalize("NFKD", texto.lower()).encode("ascii", "ignore").decode()
    return {p[:-1] if p.endswith("s") and len(p) > 4 else p
            for p in re.findall(r"[a-z0-9]+", sem_acento) if len(p) > 2 and p not in _PALAVRAS_VAZIAS}


def escolher_relacionados(cards: list[dict], *, slug: str, categoria_slug: str, n: int = 3,
                          reserva: list[str] | None = None) -> list[dict]:
    """Artigos do mesmo assunto (mais palavras em comum com o slug) primeiro; de outra área, só com 2 ou mais.
    As vagas que sobram vão para `reserva` (as leituras que a página já tem, ao refazer artigo publicado) e
    depois para a mesma área, na ordem do índice (a mais recente primeiro)."""
    alvo = _termos(slug)
    vistos = {slug}
    outros = []
    for c in cards:  # o índice repete alguns artigos (destaque + grade)
        if c["slug"] not in vistos:
            vistos.add(c["slug"])
            outros.append(c)

    def afinidade(c: dict) -> int:
        comum = len(alvo & (_termos(c["slug"]) | _termos(c["titulo"])))
        return comum if c["cat"] == categoria_slug or comum >= 2 else 0

    escolhidos = sorted((c for c in outros if afinidade(c)), key=lambda c: (afinidade(c), c["cat"] == categoria_slug),
                        reverse=True)[:n]
    por_slug = {c["slug"]: c for c in outros}
    sobra = [por_slug[s] for s in (reserva or []) if s in por_slug]
    sobra += [c for c in outros if c["cat"] == categoria_slug] + [c for c in outros if c["cat"] != categoria_slug]
    for c in sobra:
        if len(escolhidos) >= n:
            break
        if c not in escolhidos:
            escolhidos.append(c)
    return escolhidos


def _faq(html: str) -> list[tuple[str, str]]:
    m = re.search(r"<h2[^>]*>\s*Perguntas frequentes\s*</h2>(.*?)(?=<h2|<div class=\"article-cta|</article>|<section)", html, re.S | re.I)
    if not m:
        return []
    pares = re.findall(r"<h3[^>]*>(.*?)</h3>\s*(.*?)(?=<h3|$)", m.group(1), re.S)
    return [(_texto(q), _texto(r)) for q, r in pares if _texto(q) and _texto(r)]


def _schemas(html: str, slug: str, data_iso: str) -> list[dict]:
    post = {}
    for bloco in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        try:
            dado = json.loads(bloco)
        except ValueError:
            continue
        if isinstance(dado, dict) and dado.get("@type") == "BlogPosting":
            post = dado
    titulo = _texto((re.search(r"<h1[^>]*>(.*?)</h1>", html, re.S) or [None, slug])[1])
    url = f"{SITE}/blog/{slug}.html"
    post.update({
        "@context": "https://schema.org", "@type": "BlogPosting", "headline": post.get("headline") or titulo,
        "inLanguage": "pt-BR", "mainEntityOfPage": url, "url": url, "image": f"{SITE}/blog/capas/{slug}.jpg",
        "author": {"@type": "Person", "@id": ID_DRA, "name": "Dra. Letícia Barros", "jobTitle": "Advogada",
                   "identifier": "OAB/ES 39.948", "url": f"{SITE}/sobre.html", "sameAs": REDES_DRA},
        "publisher": {"@type": "LegalService", "name": "Letícia Barros Advocacia", "url": f"{SITE}/",
                      "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/logo/logo-800x800.png"}},
        "datePublished": post.get("datePublished") or data_iso, "dateModified": data_iso,
    })
    grafo = [post, {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Início", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": "Blog", "item": f"{SITE}/blog/"},
        {"@type": "ListItem", "position": 3, "name": titulo, "item": url}]}]
    perguntas = _faq(html)
    if perguntas:
        grafo.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in perguntas]})
    return grafo


def _bloco_relacionados(relacionados: list[dict]) -> str:
    cards = "\n".join(
        f'            <a href="{html_lib.escape(r["slug"])}.html" class="related-card">\n'
        f'                <span class="cat">{NOMES_AREA.get(r["cat"], "Direito")}</span>\n'
        f'                <h4>{html_lib.escape(r["titulo"])}</h4>\n            </a>' for r in relacionados)
    return ('<section class="related-posts">\n    <div class="container">\n        <div class="section-header">\n'
            '            <span class="section-tag">Continue lendo</span>\n            <h2>Outros artigos que podem<br>te interessar</h2>\n'
            f'        </div>\n        <div class="related-grid">\n{cards}\n        </div>\n    </div>\n</section>\n\n')


def aplicar_seo(html: str, *, slug: str, relacionados: list[dict], data_iso: str) -> str:
    novo_schema = "".join(f'    <script type="application/ld+json">\n{json.dumps(g, ensure_ascii=False, indent=2)}\n    </script>\n'
                          for g in _schemas(html, slug, data_iso))
    html = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', "", html, flags=re.S)
    html = html.replace("</head>", novo_schema + "</head>", 1)
    if relacionados:
        bloco = _bloco_relacionados(relacionados)
        if '<section class="related-posts">' in html:
            html = re.sub(r'<section class="related-posts">.*?</section>\s*', bloco, html, count=1, flags=re.S)
        else:
            alvo = re.search(r'(<div class="gold-line"></div>\s*)?<!-- Footer -->|<footer', html)
            posicao = alvo.start() if alvo else html.index("</body>")
            html = html[:posicao] + bloco + html[posicao:]
        if ".related-card {" not in html:
            html = html.replace("</style>", CSS_RELACIONADOS + "    </style>", 1)
    return html


def trocar_titulo_e_descricao(html: str, *, titulo: str | None, descricao: str | None) -> str:
    """Troca só o <title> e a meta description (o que aparece no Google); H1 e og:* ficam como estão.

    `None` mantém o atual. Sem meta description na página, ela é criada logo depois do <title>;
    com mais de uma (o índice do blog tinha duas), fica só a nova.
    """
    aba = re.search(r"<title>.*?</title>", html, re.S | re.I)
    if not aba:
        raise ValueError("Página sem <title>.")
    if titulo is not None:
        html = html[:aba.start()] + f"<title>{html_lib.escape(titulo, quote=False)}</title>" + html[aba.end():]
    if descricao is not None:
        meta = f'<meta name="description" content="{html_lib.escape(descricao)}">'
        atuais = list(re.finditer(r'<meta\s+[^>]*\bname="description"[^>]*>[ \t]*\n?', html, re.I))
        if atuais:
            for m in reversed(atuais[1:]):
                html = html[:m.start()] + html[m.end():]
            primeira = atuais[0]
            quebra = "\n" if primeira.group().endswith("\n") else ""
            html = html[:primeira.start()] + meta + quebra + html[primeira.end():]
        else:
            fim = re.search(r"</title>", html, re.I).end()
            html = html[:fim] + "\n" + meta + html[fim:]
    return html


class TrocaInvalida(ValueError):
    pass


def aplicar_trocas(html: str, trocas: list[dict]) -> str:
    """Revisão pontual de página já publicada: cada troca é {"de", "para", "todas"?} com texto exato.

    O trecho "de" precisa aparecer uma vez só (ou com "todas": true, quantas vezes for); se faltar,
    a página não é tocada, a não ser que o "para" já esteja lá (troca aplicada antes: reaplicar não muda nada).
    """
    for troca in trocas:
        de, para = troca["de"], troca["para"]
        vezes = html.count(de)
        if vezes == 0:
            if para and para in html:
                continue
            raise TrocaInvalida(f"Trecho não encontrado: {de[:80]!r}")
        if vezes > 1 and not troca.get("todas"):
            raise TrocaInvalida(f"Trecho aparece {vezes} vezes (use \"todas\"): {de[:80]!r}")
        html = html.replace(de, para)
    return html


def atualizar_corpo_do_artigo(html: str, *, corpo: str, titulo: str, descricao: str, data_iso: str) -> str:
    """Reescreve um artigo já publicado: troca o texto (.article-body), o H1, o tempo de leitura e os dados
    estruturados (título, descrição, data de atualização, breadcrumb e FAQ). Menu, capa, rodapé e
    "Continue lendo" ficam como estão. No H1, o que vem depois do primeiro ":" ganha o destaque dourado.
    """
    bloco = re.search(r'(<div class="article-body">)(.*?)(</div>\s*</section>\s*</article>)', html, re.S)
    if not bloco:
        raise ValueError("Página sem .article-body.")
    html = html[:bloco.start(2)] + "\n" + corpo.strip() + "\n" + html[bloco.end(2):]

    antes, sep, depois = titulo.partition(":")
    h1 = (f'{html_lib.escape(antes)}: <span class="highlight">{html_lib.escape(depois.strip())}</span>'
          if sep else html_lib.escape(titulo))
    html = re.sub(r"<h1([^>]*)>.*?</h1>", lambda m: f"<h1{m.group(1)}>{h1}</h1>", html, count=1, flags=re.S)
    minutos = max(1, round(len(_texto(corpo).split()) / 200))
    html = re.sub(r"\d+ min de leitura", f"{minutos} min de leitura", html, count=1)

    perguntas = _faq(corpo)

    def refazer(m: re.Match) -> str:
        try:
            dado = json.loads(m.group(2))
        except ValueError:
            return m.group(0)
        tipo = dado.get("@type") if isinstance(dado, dict) else None
        if tipo == "BlogPosting":
            dado.update({"headline": titulo, "description": descricao, "dateModified": data_iso})
        elif tipo == "BreadcrumbList" and dado.get("itemListElement"):
            dado["itemListElement"][-1]["name"] = titulo
        elif tipo == "FAQPage":
            if not perguntas:
                return ""
            dado["mainEntity"] = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}}
                                  for q, r in perguntas]
        else:
            return m.group(0)
        return f"{m.group(1)}\n{json.dumps(dado, ensure_ascii=False, indent=2)}\n{m.group(3)}"

    return re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', refazer, html, flags=re.S)


def capa_para_jpg(conteudo: bytes, largura_max: int = 1200) -> bytes:
    try:
        imagem = Image.open(io.BytesIO(conteudo))
        imagem.load()
    except Exception:
        return conteudo
    imagem = imagem.convert("RGB")
    if imagem.width > largura_max:
        imagem = imagem.resize((largura_max, round(imagem.height * largura_max / imagem.width)), Image.LANCZOS)
    saida = io.BytesIO()
    imagem.save(saida, "JPEG", quality=82, optimize=True, progressive=True)
    return saida.getvalue()
