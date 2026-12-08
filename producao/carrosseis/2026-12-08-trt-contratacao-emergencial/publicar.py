"""Roda DENTRO do container da API. Publica JÁ o carrossel da contratação emergencial (Postar agora) e, se der certo,
o story que avisa do post novo. Jessica aprovou em 08/12/2026: "pode postar agora como destaque e faça um storie".

Uso: docker compose exec -T -e PYTHONPATH=/app api python /tmp/trt/publicar.py /tmp/trt/textos.json [--aplicar]
Imagens em /app/media/trt-contratacao-2026-12-08-1..5.jpg e /app/media/story-trt-contratacao-2026-12-08.jpg."""
import asyncio
import json
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

from sqlalchemy import select

from app.config import settings
from app.core.crypto import decrypt_token
from app.db import SessionLocal
from app.integrations.social.instagram_api import InstagramAPI
from app.models.content_piece import ContentPiece
from app.models.pauta import Pauta
from app.models.scheduled_post import ScheduledPost
from app.services.instagram_publisher import _conexao_ativa, publicar_agora

ARQS = [f"trt-contratacao-2026-12-08-{i}.jpg" for i in range(1, 6)]
STORY = "story-trt-contratacao-2026-12-08.jpg"
LETICIA = uuid.UUID("ee0338d3-9339-41e4-a154-de90559d7fda")  # Advogada Letícia Barros; nunca outro cliente
TITULO = "Greve do Transcol: Justiça libera contratação emergencial"
TITULO_STORY = "Story: post novo (contratação emergencial)"


async def main(aplicar: bool) -> None:
    textos = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    falta = [a for a in [*ARQS, STORY] if not (Path("/app/media") / a).exists()]
    if falta:
        print("SEM ARQUIVO", falta)
        return
    url = lambda a: f"{settings.PUBLIC_API_URL}/media/{a}"  # noqa: E731
    agora = datetime.now(timezone(timedelta(hours=-3)))
    async with SessionLocal() as db:
        ja = (await db.execute(select(ScheduledPost).where(ScheduledPost.titulo == TITULO))).scalars().first()
        if ja:
            print("já existe", ja.id, ja.status, ja.platform_post_id)
            return
        print("tenant", LETICIA, "| imagens", url(ARQS[0]), "| hora", agora.strftime("%H:%M"))
        if not aplicar:
            return
        pauta = Pauta(tenant_id=LETICIA, titulo=TITULO, angulo="carrossel", area="Direito Trabalhista", origem="manual",
                      fonte="A Gazeta ES 08/12/2026 (instagram.com/p/DgsFr6_hmEu), formato B fato do dia",
                      relevante_para_conteudo=True, status="em_producao", data_editorial=agora.date())
        db.add(pauta)
        await db.flush()
        corpo = {"imagens": [url(a) for a in ARQS], "legenda": textos["legenda"],
                 "primeiro_comentario": textos["primeiro_comentario"], "alt": textos["alt"],
                 "estilo": "fato-do-dia-b-5p", "rotulo_ia": False,
                 "programacao": {"data": agora.date().isoformat(), "hora": agora.strftime("%H:%M")}}
        peca = ContentPiece(tenant_id=LETICIA, pauta_id=pauta.id, tipo="carrossel", status="aprovado", corpo=corpo)
        db.add(peca)
        await db.flush()
        ag = ScheduledPost(tenant_id=LETICIA, content_piece_id=peca.id, titulo=TITULO, canal="instagram",
                           formato="carrossel", data_agendada=agora.date(), horario=agora.strftime("%H:%M"),
                           status="publicando")  # fora da fila do robô: não sai em dobro
        db.add(ag)
        await db.commit()
        post_id = await publicar_agora(db, ag, peca)
        print("CARROSSEL NO AR", post_id, "peça", peca.id, "agendamento", ag.id)

        conexao = await _conexao_ativa(db, LETICIA)
        api = InstagramAPI(page_token=decrypt_token(conexao.access_token_encrypted))
        story_id = await api.publicar_story(conexao.ig_user_id, url(STORY))
        peca_s = ContentPiece(tenant_id=LETICIA, pauta_id=pauta.id, tipo="stories", status="publicado",
                              corpo={"imagens": [url(STORY)], "importado": True, "legenda": ""})
        db.add(peca_s)
        await db.flush()
        db.add(ScheduledPost(tenant_id=LETICIA, content_piece_id=peca_s.id, titulo=TITULO_STORY, canal="instagram",
                             formato="story", data_agendada=agora.date(), horario=agora.strftime("%H:%M"),
                             status="publicado", platform_post_id=story_id))
        await db.commit()
        print("STORY NO AR", story_id)


asyncio.run(main("--aplicar" in sys.argv))
