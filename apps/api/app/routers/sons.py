"""Vozes e efeitos da conta (pedido da Jessica, 15/12/2026: "como se fosse uma biblioteca"): ouvir cada voz de
narração e cada efeito sonoro, com crédito, licença e quando usar. Quem cadastra é o Claude do projeto do cliente, pelo
MCP. Cada cliente vê só a própria biblioteca.

    GET    /sons                  → fichas: vozes primeiro, depois efeitos por categoria
    PUT    /sons/{codigo}         → cria ou atualiza a ficha (o áudio fica como está)
    PUT    /sons/{codigo}/audio   → troca o áudio (mp3, ogg ou wav)
    GET    /sons/{codigo}/audio   → o áudio, só com login
    DELETE /sons/{codigo}
"""
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Path, Response, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.db import get_db
from app.models.som import Som
from app.models.user import User

router = APIRouter(prefix="/sons", tags=["sons"])
Banco = Annotated[AsyncSession, Depends(get_db)]
Usuario = Annotated[User, Depends(get_current_user)]
Codigo = Annotated[str, Path(pattern=r"^[A-Za-z0-9_.-]{1,80}$")]

AUDIO_MAXIMO = 900_000  # shortcut: abaixo do 1 MB padrão do nginx, como a prévia das Inspirações


class Ficha(BaseModel):
    tipo: Literal["voz", "efeito"]
    nome: str = Field(min_length=1, max_length=80)
    categoria: str = Field(default="", max_length=40)
    quando_usar: str = Field(default="", max_length=500)
    credito: str = Field(default="", max_length=200)
    licenca: str = Field(default="", max_length=80)
    fonte: str = Field(default="", max_length=500, pattern=r"^(https?://\S+)?$")


def _tipo_do_audio(dados: bytes) -> str | None:
    if dados[:4] == b"OggS":
        return "audio/ogg"
    if dados[:3] == b"ID3" or (len(dados) > 1 and dados[0] == 0xFF and dados[1] & 0xE0 == 0xE0):
        return "audio/mpeg"
    if dados[:4] == b"RIFF" and dados[8:12] == b"WAVE":
        return "audio/wav"
    return None


async def _do_cliente(db: AsyncSession, user: User, codigo: str) -> Som | None:
    return (await db.execute(select(Som).where(Som.tenant_id == user.tenant_id, Som.codigo == codigo))).scalar_one_or_none()


@router.get("")
async def listar(db: Banco, user: Usuario) -> list[dict]:
    linhas = (await db.execute(select(Som.codigo, Som.ficha, Som.audio.is_not(None)).where(Som.tenant_id == user.tenant_id))).all()
    itens = [{"codigo": c, "tem_audio": tem, **f} for c, f, tem in linhas]
    return sorted(itens, key=lambda s: (s["tipo"] != "voz", s["categoria"].lower(), s["nome"].lower()))


@router.put("/{codigo}")
async def salvar(codigo: Codigo, dados: Ficha, db: Banco, user: Usuario) -> dict:
    item = await _do_cliente(db, user, codigo)
    if item is None:
        item = Som(tenant_id=user.tenant_id, codigo=codigo)
        db.add(item)
    item.ficha = dados.model_dump()
    await db.commit()
    tem = (await db.execute(select(Som.audio.is_not(None)).where(Som.id == item.id))).scalar_one()
    return {"codigo": codigo, "tem_audio": tem, **item.ficha}


@router.put("/{codigo}/audio", status_code=204)
async def enviar_audio(codigo: Codigo, arquivo: UploadFile, db: Banco, user: Usuario) -> Response:
    item = await _do_cliente(db, user, codigo)
    if item is None:
        raise HTTPException(status_code=404, detail="Som não encontrado.")
    dados = await arquivo.read(AUDIO_MAXIMO + 1)
    if len(dados) > AUDIO_MAXIMO:
        raise HTTPException(status_code=422, detail="O áudio passa de 900 KB.")
    tipo = _tipo_do_audio(dados)
    if tipo is None:
        raise HTTPException(status_code=422, detail="O áudio precisa ser MP3, OGG ou WAV.")
    item.audio, item.tipo_audio = dados, tipo
    await db.commit()
    return Response(status_code=204)


@router.get("/{codigo}/audio")
async def ouvir(codigo: Codigo, db: Banco, user: Usuario) -> Response:
    linha = (await db.execute(select(Som.audio, Som.tipo_audio).where(
        Som.tenant_id == user.tenant_id, Som.codigo == codigo))).one_or_none()
    if linha is None or linha.audio is None:
        raise HTTPException(status_code=404, detail="Áudio não encontrado.")
    # no-store: o mesmo endereço serve a todos os clientes do seletor.
    return Response(linha.audio, media_type=linha.tipo_audio,
                    headers={"Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff"})


@router.delete("/{codigo}", status_code=204)
async def apagar(codigo: Codigo, db: Banco, user: Usuario) -> Response:
    item = await _do_cliente(db, user, codigo)
    if item is None:
        raise HTTPException(status_code=404, detail="Som não encontrado.")
    await db.delete(item)
    await db.commit()
    return Response(status_code=204)
