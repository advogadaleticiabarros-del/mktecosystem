"""Roda DENTRO do container da API: cria o artigo da greve do Transcol como peça aprovada no blog e publica já,
pelo mesmo publicador do robô (artigo, capa, índice, sitemap, llms.txt, IndexNow e Bing).
Jessica aprovou em 07/12/2026: "pode postar no nosso blog".

Uso: docker compose exec -T -e PYTHONPATH=/app api python /tmp/greve_artigo.py /tmp/greve_artigo.json [--aplicar]
A capa precisa estar em /app/media/greve-artigo-capa-2026-12-07.jpg."""
import asyncio
import json
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

from sqlalchemy import select

from app.db import SessionLocal
from app.models.content_piece import ContentPiece
from app.models.pauta import Pauta
from app.models.scheduled_post import ScheduledPost
from app.services.agendamento_horario import horario_ja_chegou
from app.services.blog_publisher import publicar_agendamentos_prontos

LETICIA = uuid.UUID("ee0338d3-9339-41e4-a154-de90559d7fda")  # Advogada Letícia Barros; nunca outro cliente
CAPA = "greve-artigo-capa-2026-12-07.jpg"


async def main(aplicar: bool) -> None:
    a = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if not (Path("/app/media") / CAPA).exists():
        print("SEM CAPA")
        return
    agora = datetime.now(timezone(timedelta(hours=-3)))
    utc = datetime.now(timezone.utc)
    async with SessionLocal() as db:
        ja = (await db.execute(select(ScheduledPost).where(ScheduledPost.titulo == a["titulo"]))).scalars().first()
        if ja:
            print("já existe", ja.id, ja.status, ja.platform_post_id)
            return
        vencidos = [s for s in (await db.execute(select(ScheduledPost).where(
            ScheduledPost.canal == "blog", ScheduledPost.status == "pronto",
            ScheduledPost.data_agendada <= utc.date()))).scalars()
            if horario_ja_chegou(s.data_agendada, s.horario, utc)]
        print("outros artigos vencidos na fila:", [(s.titulo, str(s.data_agendada), s.horario) for s in vencidos])
        if vencidos:
            print("PARADO: publicar agora levaria esses juntos")
            return
        if not aplicar:
            return
        pauta = Pauta(tenant_id=LETICIA, titulo=a["titulo"], angulo="artigo", area=a["categoria"], origem="manual",
                      fonte="Greve do Transcol, notícias de 07/12/2026", relevante_para_conteudo=True,
                      status="em_producao", data_editorial=agora.date())
        db.add(pauta)
        await db.flush()
        corpo = {"titulo": a["titulo"], "slug": a["slug"], "meta_description": a["meta"], "resumo": a["resumo"],
                 "html": a["html"], "capa_arquivo": CAPA, "post_google": a.get("post_google", "")}
        peca = ContentPiece(tenant_id=LETICIA, pauta_id=pauta.id, tipo="artigo", status="aprovado", corpo=corpo)
        db.add(peca)
        await db.flush()
        ag = ScheduledPost(tenant_id=LETICIA, content_piece_id=peca.id, titulo=a["titulo"], canal="blog",
                           formato="artigo", data_agendada=agora.date(), horario=agora.strftime("%H:%M"),
                           status="pronto")
        db.add(ag)
        await db.commit()
        n = await publicar_agendamentos_prontos(db)
        await db.refresh(ag)
        print("publicados", n, "|", ag.status, ag.platform_post_id, "| peça", peca.id)


asyncio.run(main("--aplicar" in sys.argv))
