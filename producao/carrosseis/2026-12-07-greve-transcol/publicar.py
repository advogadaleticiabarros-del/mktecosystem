"""Roda DENTRO do container da API: cria o carrossel da greve do Transcol como peça aprovada e põe na fila
com o horário de agora; o robô do Instagram (a cada 5 min) publica. Jessica aprovou em 07/12/2026: "Pode postar, ficou otimo".

Uso: docker compose exec -T -e PYTHONPATH=/app api python /tmp/greve/publicar.py /tmp/greve/textos.json [--aplicar]
As imagens precisam estar em /app/media/greve-transcol-2026-12-07-1..6.jpg."""
import asyncio
import json
import uuid
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from sqlalchemy import select

from app.config import settings
from app.db import SessionLocal
from app.models.content_piece import ContentPiece
from app.models.pauta import Pauta
from app.models.scheduled_post import ScheduledPost

ARQS = [f"greve-transcol-2026-12-07-{i}.jpg" for i in range(1, 7)]
LETICIA = uuid.UUID("ee0338d3-9339-41e4-a154-de90559d7fda")  # Advogada Letícia Barros; nunca outro cliente
TITULO = "Greve do Transcol: pode descontar o meu dia?"


async def main(aplicar: bool) -> None:
    textos = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    falta = [a for a in ARQS if not (Path("/app/media") / a).exists()]
    if falta:
        print("SEM ARQUIVO", falta)
        return
    imagens = [f"{settings.PUBLIC_API_URL}/media/{a}" for a in ARQS]
    agora = datetime.now(timezone(timedelta(hours=-3)))
    async with SessionLocal() as db:
        ja = (await db.execute(select(ScheduledPost).where(ScheduledPost.titulo == TITULO))).scalars().first()
        if ja:
            print("já existe", ja.id, ja.status, ja.platform_post_id)
            return
        tenant = LETICIA
        print("tenant", tenant, "| imagens", imagens[0], "| hora", agora.strftime("%H:%M"))
        if not aplicar:
            return
        pauta = Pauta(tenant_id=tenant, titulo=TITULO, angulo="carrossel", area="Direito Trabalhista", origem="manual",
                      fonte="Greve do Transcol, notícias de 07/12/2026 (gerar.py próprio, 6 páginas)",
                      relevante_para_conteudo=True, status="em_producao", data_editorial=agora.date())
        db.add(pauta)
        await db.flush()
        corpo = {"imagens": imagens, "legenda": textos["legenda"], "primeiro_comentario": textos["primeiro_comentario"],
                 "alt": textos["alt"], "estilo": "carrossel-greve-6p", "rotulo_ia": False,
                 "programacao": {"data": agora.date().isoformat(), "hora": agora.strftime("%H:%M")}}
        peca = ContentPiece(tenant_id=tenant, pauta_id=pauta.id, tipo="carrossel", status="aprovado", corpo=corpo)
        db.add(peca)
        await db.flush()
        ag = ScheduledPost(tenant_id=tenant, content_piece_id=peca.id, titulo=TITULO, canal="instagram",
                           formato="carrossel", data_agendada=agora.date(), horario=agora.strftime("%H:%M"),
                           status="pronto")  # o robô da fila (a cada 5 min) publica
        db.add(ag)
        await db.commit()
        print("NA FILA", "peça", peca.id, "agendamento", ag.id)


asyncio.run(main("--aplicar" in sys.argv))
