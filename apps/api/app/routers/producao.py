"""Produção (pedido de 01/12/2026): ver o editorial, escolher a data e baixar o que foi produzido.

GET  /producao/editorial?inicio=AAAA-MM-DD&dias=28  → grade semanal prevista + o que já está em cada dia
GET  /producao/sem-data                             → peças guardadas sem data (tiradas do lugar por outra)
POST /producao/{peca}/programar {data, hora, se_ocupado?} → 409 com o ocupante se o dia já tem post
GET  /producao/{peca}/baixar                        → .zip com as páginas e um textos.txt (legenda, comentário, alt)
POST /producao/importar [peças]                     → peças feitas fora do Orbit (services/importacao.py)
Regras do editorial em `services/editorial.py`.
"""
import io
import re
import uuid
import zipfile
from datetime import date, timedelta
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Body, Depends, HTTPException, Query
from fastapi.responses import Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.db import get_db
from app.models.content_piece import ContentPiece
from app.models.pauta import Pauta
from app.models.scheduled_post import ScheduledPost
from app.models.tenant import TenantConfig
from app.models.user import User
from app.routers.media import MEDIA_DIR
from app.services import editorial as ed
from app.services.importacao import ImportacaoInvalida, PecaImportada, importar_peca
from app.services.agendamento_horario import hoje_brasilia

router = APIRouter(prefix="/producao", tags=["producao"])

Banco = Annotated[AsyncSession, Depends(get_db)]
Usuario = Annotated[User, Depends(get_current_user)]


async def _peca(db: AsyncSession, piece_id: uuid.UUID, tenant_id: uuid.UUID) -> ContentPiece:
    peca = (await db.execute(select(ContentPiece).where(
        ContentPiece.id == piece_id, ContentPiece.tenant_id == tenant_id))).scalar_one_or_none()
    if peca is None:
        raise HTTPException(status_code=404, detail="Peça não encontrada")
    return peca


@router.get("/editorial")
async def editorial(db: Banco, user: Usuario, inicio: date | None = None,
                    dias: Annotated[int, Query(ge=1, le=92)] = 28) -> dict:
    cfg = (await db.execute(select(TenantConfig).where(TenantConfig.tenant_id == user.tenant_id))).scalar_one_or_none()
    grade = ((cfg.canais if cfg else None) or {}).get("grade_semanal") or {}
    comeco = inicio or hoje_brasilia() + timedelta(days=1)
    return {"inicio": comeco.isoformat(), "dias": await ed.editorial(db, user.tenant_id, comeco, dias, grade)}


@router.post("/importar")
async def importar(pecas: Annotated[list[PecaImportada], Body(max_length=50)], db: Banco, user: Usuario) -> list[dict]:
    """Até 50 peças por pedido, todas no cliente do login. Importar de novo a mesma `origem_id` atualiza."""
    saida = []
    for p in pecas:
        try:
            saida.append({"origem_id": p.origem_id, **await importar_peca(db, user.tenant_id, p)})
        except ImportacaoInvalida as e:
            await db.rollback()
            saida.append({"origem_id": p.origem_id, "erro": str(e)})
    return saida


@router.get("/sem-data")
async def sem_data(db: Banco, user: Usuario) -> list[dict]:
    return await ed.sem_data(db, user.tenant_id)


class ProgramarIn(BaseModel):
    data: date
    hora: str = "12:00"
    se_ocupado: str | None = None  # "substituir" | "junto"


@router.post("/{piece_id}/programar")
async def programar(piece_id: uuid.UUID, payload: ProgramarIn, db: Banco, user: Usuario) -> dict:
    peca = await _peca(db, piece_id, user.tenant_id)
    try:
        r = await ed.programar(db, peca, payload.data, payload.hora, payload.se_ocupado)
    except ed.DataOcupada as ocupado:
        await db.rollback()
        raise HTTPException(status_code=409, detail={"mensagem": str(ocupado), "ocupante": ocupado.ocupante}) from None
    except ed.DataInvalida as erro:
        await db.rollback()
        raise HTTPException(status_code=422, detail=str(erro)) from None
    await db.commit()
    return r


def _arquivo_local(url: str) -> Path | None:
    """URL pública da mídia (…/media/nome.jpg) → arquivo na pasta de mídia, sem sair dela."""
    if "/media/" not in url:
        return None
    pasta = Path(MEDIA_DIR).resolve()
    caminho = (pasta / url.split("/media/", 1)[1].split("?")[0]).resolve()
    return caminho if caminho.is_file() and pasta in caminho.parents else None


def _slug(texto: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", texto.lower().encode("ascii", "ignore").decode()).strip("-")[:50] or "peca"


@router.get("/{piece_id}/baixar")
async def baixar(piece_id: uuid.UUID, db: Banco, user: Usuario) -> Response:
    peca = await _peca(db, piece_id, user.tenant_id)
    corpo = peca.corpo or {}
    urls = corpo.get("imagens") or ([corpo["imagem"]] if corpo.get("imagem") else [])
    arquivos = [(u, _arquivo_local(u)) for u in urls]
    if not urls or any(a is None for _, a in arquivos):
        raise HTTPException(status_code=404, detail="A arte desta peça não está no servidor para baixar.")

    sp = (await db.execute(select(ScheduledPost).where(ScheduledPost.content_piece_id == peca.id))).scalar_one_or_none()
    prog = corpo.get("programacao") or {}
    quando = (f"{sp.data_agendada.strftime('%d/%m/%Y')} às {sp.horario}" if sp else
              f"{date.fromisoformat(prog['data']).strftime('%d/%m/%Y')} às {prog.get('hora', '12:00')} (ainda não aprovada)"
              if prog.get("data") else "sem data")
    textos = corpo.get("textos") or {}
    txt = "\n\n".join([f"Data: {quando}", f"LEGENDA\n{corpo.get('legenda', '')}",
                       f"PRIMEIRO COMENTÁRIO\n{corpo.get('primeiro_comentario', '')}",
                       f"TEXTO ALTERNATIVO\n{textos.get('alt') or corpo.get('alt', '')}"]) + "\n"

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as z:
        for i, (_, arquivo) in enumerate(arquivos, start=1):
            z.write(arquivo, f"pagina-{i:02d}{arquivo.suffix}" if len(arquivos) > 1 else f"arte{arquivo.suffix}")
        z.writestr("textos.txt", txt)
    pauta = await db.get(Pauta, peca.pauta_id) if peca.pauta_id else None
    nome = f"{(sp.data_agendada.isoformat() + '-') if sp else ''}{_slug(pauta.titulo if pauta else peca.tipo)}.zip"
    return Response(buffer.getvalue(), media_type="application/zip",
                    headers={"Content-Disposition": f'attachment; filename="{nome}"'})
