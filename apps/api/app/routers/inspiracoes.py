"""Inspirações da conta (pedido da Jessica, 14/12/2026): estilos de vídeo com prévia e pedido pronto para copiar.
Quem cadastra é o Claude do projeto de cada cliente, pelo MCP; a tela só mostra. Cada cliente vê só o próprio catálogo.

    GET    /inspiracoes                   → fichas, as mais novas primeiro
    PUT    /inspiracoes/{codigo}          → cria ou atualiza a ficha (a prévia fica como está)
    PUT    /inspiracoes/{codigo}/previa   → troca o vídeo da prévia (mp4)
    GET    /inspiracoes/{codigo}/previa   → o vídeo, só com login
    DELETE /inspiracoes/{codigo}
"""
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Path, Response, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.db import get_db
from app.models.inspiracao import Inspiracao
from app.models.user import User

router = APIRouter(prefix="/inspiracoes", tags=["inspiracoes"])
Banco = Annotated[AsyncSession, Depends(get_db)]
Usuario = Annotated[User, Depends(get_current_user)]
Codigo = Annotated[str, Path(pattern=r"^[A-Za-z0-9_-]{1,60}$")]

# shortcut: abaixo do 1 MB que o nginx aceita por padrão; para prévias maiores, subir também o client_max_body_size
PREVIA_MAXIMA = 900_000


class Ficha(BaseModel):
    nome: str = Field(min_length=1, max_length=80)
    autor: str = Field(default="", max_length=80)
    link: str = Field(default="", max_length=500, pattern=r"^(https?://\S+)?$")
    filma: bool = False
    fundo: Literal["claro", "escuro", "misto"] = "misto"
    resumo: str = Field(min_length=1, max_length=500)
    tracos: list[Annotated[str, Field(max_length=300)]] = Field(default_factory=list, max_length=12)
    adaptacao: str = Field(default="", max_length=500)
    cuidado: str = Field(default="", max_length=500)


async def _do_cliente(db: AsyncSession, user: User, codigo: str) -> Inspiracao | None:
    return (await db.execute(select(Inspiracao).where(
        Inspiracao.tenant_id == user.tenant_id, Inspiracao.codigo == codigo))).scalar_one_or_none()


async def _existente(db: AsyncSession, user: User, codigo: str) -> Inspiracao:
    item = await _do_cliente(db, user, codigo)
    if item is None:
        raise HTTPException(status_code=404, detail="Inspiração não encontrada.")
    return item


@router.get("")
async def listar(db: Banco, user: Usuario) -> list[dict]:
    linhas = await db.execute(
        select(Inspiracao.codigo, Inspiracao.ficha, Inspiracao.previa.is_not(None))
        .where(Inspiracao.tenant_id == user.tenant_id).order_by(Inspiracao.criado_em.desc()))
    return [{"codigo": codigo, "tem_previa": tem, **ficha} for codigo, ficha, tem in linhas]


@router.put("/{codigo}")
async def salvar(codigo: Codigo, dados: Ficha, db: Banco, user: Usuario) -> dict:
    item = await _do_cliente(db, user, codigo)
    if item is None:
        item = Inspiracao(tenant_id=user.tenant_id, codigo=codigo)
        db.add(item)
    item.ficha = dados.model_dump()
    await db.commit()
    tem = (await db.execute(select(Inspiracao.previa.is_not(None)).where(Inspiracao.id == item.id))).scalar_one()
    return {"codigo": codigo, "tem_previa": tem, **item.ficha}


@router.put("/{codigo}/previa", status_code=204)
async def enviar_previa(codigo: Codigo, arquivo: UploadFile, db: Banco, user: Usuario) -> Response:
    item = await _existente(db, user, codigo)
    video = await arquivo.read(PREVIA_MAXIMA + 1)
    if len(video) > PREVIA_MAXIMA:
        raise HTTPException(status_code=422, detail="A prévia passa de 900 KB: corte para 12 segundos e reduza o tamanho.")
    if video[4:8] != b"ftyp":
        raise HTTPException(status_code=422, detail="A prévia precisa ser um vídeo MP4.")
    item.previa = video
    await db.commit()
    return Response(status_code=204)


@router.get("/{codigo}/previa")
async def ver_previa(codigo: Codigo, db: Banco, user: Usuario) -> Response:
    video = (await db.execute(select(Inspiracao.previa).where(
        Inspiracao.tenant_id == user.tenant_id, Inspiracao.codigo == codigo))).scalar_one_or_none()
    if video is None:
        raise HTTPException(status_code=404, detail="Prévia não encontrada.")
    # no-store: o endereço é o mesmo para todos os clientes do seletor; o navegador não pode reaproveitar.
    return Response(video, media_type="video/mp4",
                    headers={"Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff"})


@router.delete("/{codigo}", status_code=204)
async def apagar(codigo: Codigo, db: Banco, user: Usuario) -> Response:
    await db.delete(await _existente(db, user, codigo))
    await db.commit()
    return Response(status_code=204)
