"""Roda DENTRO do container da API: SEO e alcance do artigo da greve do Transcol (07/12/2026, pedido da Jessica:
"faça tudo que precisa fazer para ranquear no google e ter alcance e mais chances de cliques").

1. Artigo: refaz o HTML com os links internos novos, o "Continue lendo" do mesmo assunto (desconto no salário,
   banco de horas, carga horária) e o <title> curto (cabe no Google); a peça no Orbit fica com o mesmo corpo.
2. Links de entrada: quadro "Greve de ônibus" nos artigos de desconto no salário e de banco de horas.
3. Post no Perfil da Empresa (Google), aprovado para agora, com "Saiba mais" para o artigo.
4. Bing Webmaster: envia as 3 URLs alteradas.
Originais guardados em /tmp/site-bkp-greve/ (copiar para /root/orbit-backups).

Uso: docker compose exec -T -e PYTHONPATH=/app api python /tmp/seo_greve.py /tmp/greve_artigo.json [--aplicar]"""
import asyncio
import json
import sys
import uuid
from datetime import date, datetime, timezone
from pathlib import Path

from sqlalchemy import select

from app.config import settings
from app.db import SessionLocal
from app.integrations.publish.sftp_client import SFTPClient
from app.models.content_piece import ContentPiece
from app.models.presenca_google import GooglePost
from app.services.blog_seo import aplicar_seo, cards_do_indice, trocar_titulo_e_descricao
from app.services.chaves_api import obter_chave
from app.services.render_artigo_blog import renderizar_artigo_html
from app.services.site_descoberta import avisar_bing

LETICIA = uuid.UUID("ee0338d3-9339-41e4-a154-de90559d7fda")
PECA = uuid.UUID("1647870b-4cd3-45ae-ac33-8ce073ccfce5")
BASE = "https://advogadaleticiabarros.com.br/blog/"
TITULO_ABA = "Greve do Transcol: patrão pode descontar o dia de falta?"
RELACIONADOS = ["desconto-no-salario-o-que-a-empresa-pode-descontar", "banco-de-horas-regras-e-fim-da-6x1",
                "carga-horaria-maxima-clt"]
ENTRADA = {"desconto-no-salario-o-que-a-empresa-pode-descontar": "Faltou por causa da greve do Transcol? Veja",
           "banco-de-horas-regras-e-fim-da-6x1": "Faltou ou atrasou por causa da greve do Transcol? Veja"}
GOOGLE_TEXTO = ("Greve do Transcol: o patrão pode descontar o dia de quem não conseguiu chegar ao trabalho? Em regra, "
                "a falta pode ser descontada, mas existem saídas: força maior quando o ônibus era o único meio, "
                "convenção coletiva, trabalho de casa e compensação de horas. No blog, explicamos a regra da CLT, "
                "o que acontece com o atraso e quais provas guardar.")
GOOGLE_IMAGEM = "google-greve-transcol-2026-12-07.jpg"
BKP = Path("/tmp/site-bkp-greve")


def quadro(slug_artigo: str, frase: str, nl: str) -> str:
    return (f'<div class="callout-box">{nl}<h4>Greve de ônibus</h4>{nl}<p>{frase} <a href="{slug_artigo}.html">'
            f'quando o patrão pode descontar o dia de falta</a>.</p>{nl}</div>{nl}{nl}')


async def main(aplicar: bool) -> None:
    a = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    slug = a["slug"]
    p = settings.BLOG_SFTP_PATH
    sftp = SFTPClient(host=settings.BLOG_SFTP_HOST, port=settings.BLOG_SFTP_PORT, user=settings.BLOG_SFTP_USER,
                      password=settings.BLOG_SFTP_PASSWORD)
    try:
        BKP.mkdir(exist_ok=True)
        indice = (await sftp.download(f"{p}index.html")).decode("utf-8")
        cards = {c["slug"]: c for c in cards_do_indice(indice)}
        rel = [cards[s] for s in RELACIONADOS if s in cards]
        print("relacionados:", [r["slug"] for r in rel])

        # 1. artigo
        atual = await sftp.download(f"{p}{slug}.html")
        (BKP / f"{slug}.html").write_bytes(atual)
        html = renderizar_artigo_html(titulo=a["titulo"], meta_description=a["meta"], categoria=a["categoria"],
                                      resumo=a["resumo"], corpo_html=a["html"], slug=slug,
                                      data_publicacao=date.fromisoformat(a["data"]))
        html = aplicar_seo(html, slug=slug, relacionados=rel, data_iso=a["data"])
        html = trocar_titulo_e_descricao(html, titulo=TITULO_ABA, descricao=None)
        print("artigo:", len(atual), "->", len(html.encode()), "| links:",
              [s for s in RELACIONADOS if f'href="{s}.html"' in html])

        # 2. links de entrada
        novos = {}
        for alvo, frase in ENTRADA.items():
            b = await sftp.download(f"{p}{alvo}.html")
            (BKP / f"{alvo}.html").write_bytes(b)
            t = b.decode("utf-8")
            if f'href="{slug}.html"' in t:
                print(alvo, ": já tem o link")
                continue
            nl = "\r\n" if "\r\n" in t else "\n"
            marca = "<h2>Perguntas frequentes</h2>"
            if marca not in t:
                print(alvo, ": SEM 'Perguntas frequentes', não mexi")
                continue
            novos[alvo] = t.replace(marca, quadro(slug, frase, nl) + marca, 1)
            print(alvo, ": quadro antes das perguntas frequentes")

        if not aplicar:
            return
        await sftp.upload(f"{p}{slug}.html", html.encode("utf-8"))
        for alvo, t in novos.items():
            await sftp.upload(f"{p}{alvo}.html", t.encode("utf-8"))
    finally:
        await sftp.close()

    async with SessionLocal() as db:
        peca = await db.get(ContentPiece, PECA)
        peca.corpo = {**peca.corpo, "html": a["html"], "titulo_aba": TITULO_ABA}
        ja = (await db.execute(select(GooglePost).where(GooglePost.link == f"{BASE}{slug}.html"))).scalars().first()
        if ja:
            print("post do Google já existe", ja.id, ja.status)
        elif (Path("/app/media") / GOOGLE_IMAGEM).exists():
            db.add(GooglePost(tenant_id=LETICIA, texto=GOOGLE_TEXTO, botao="LEARN_MORE", link=f"{BASE}{slug}.html",
                              imagem_url=f"{settings.PUBLIC_API_URL}/media/{GOOGLE_IMAGEM}",
                              publicar_em=datetime.now(timezone.utc), status="aprovado"))
            print("post do Google aprovado para agora")
        else:
            print("SEM IMAGEM do post do Google")
        await db.commit()
        chave = await obter_chave(db, LETICIA, "bing")
    urls = [f"{BASE}{slug}.html"] + [f"{BASE}{s}.html" for s in novos]
    print("bing:", await avisar_bing(chave, urls) if chave else "sem chave", urls)


asyncio.run(main("--aplicar" in sys.argv))
