"""Roteiros e copys de Reels (pedido da Jessica, 22/12/2026: "crie um novo módulo roteiros, e copys para reels").
Quem escreve é o Claude do projeto do cliente, pelo MCP; na tela a Jessica lê, copia e muda o status.
Cada cliente vê só os próprios roteiros.

    GET    /roteiros?de=&ate=          → roteiros por data e hora (período opcional, inclusivo)
    PUT    /roteiros/{codigo}          → cria ou atualiza; texto diferente do aprovado volta a rascunho
    PATCH  /roteiros/{codigo}/status   → rascunho | aprovado | produzido | publicado
    DELETE /roteiros/{codigo}
"""
import re
from datetime import date
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Path, Response
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.db import get_db
from app.models.roteiro import Roteiro
from app.models.user import User

router = APIRouter(prefix="/roteiros", tags=["roteiros"])
Banco = Annotated[AsyncSession, Depends(get_db)]
Usuario = Annotated[User, Depends(get_current_user)]
Codigo = Annotated[str, Path(pattern=r"^[A-Za-z0-9_-]{1,80}$")]
Status = Literal["rascunho", "aprovado", "produzido", "publicado"]

MAX_HASHTAGS = 5  # política da Meta (docs/MANUAL_CONTEUDO_REDES.md)


class Cena(BaseModel):
    tempo: str = Field(default="", max_length=20)
    tela: str = Field(default="", max_length=400)
    fala: str = Field(default="", max_length=800)


class Ficha(BaseModel):
    data: date
    hora: str = Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    serie: Literal["mito-ou-lei", "flagrante", "domingo-com-a-dra", "outro"]
    titulo: str = Field(min_length=1, max_length=160)
    veredito: Literal["mito", "lei", ""] = ""
    capa: str = Field(default="", max_length=200)
    gancho: str = Field(min_length=1, max_length=400)
    cenas: list[Cena] = Field(min_length=1, max_length=12)
    fechamento: str = Field(default="", max_length=400)
    legenda: str = Field(min_length=1, max_length=2200)
    primeiro_comentario: str = Field(default="", max_length=1000)
    base_legal: str = Field(default="", max_length=600)
    quem_grava: Literal["dra", "motor"] = "motor"
    duracao: str = Field(default="", max_length=20)
    observacoes: str = Field(default="", max_length=1500)

    @field_validator("legenda")
    @classmethod
    def _hashtags(cls, v: str) -> str:
        if len(re.findall(r"#\w+", v)) > MAX_HASHTAGS:
            raise ValueError(f"No máximo {MAX_HASHTAGS} hashtags na legenda (regra da Meta).")
        return v


class NovoStatus(BaseModel):
    status: Status


def _saida(item: Roteiro) -> dict:
    return {"codigo": item.codigo, "status": item.status, **item.ficha}


async def _do_cliente(db: AsyncSession, user: User, codigo: str) -> Roteiro | None:
    return (await db.execute(select(Roteiro).where(
        Roteiro.tenant_id == user.tenant_id, Roteiro.codigo == codigo))).scalar_one_or_none()


async def _existente(db: AsyncSession, user: User, codigo: str) -> Roteiro:
    item = await _do_cliente(db, user, codigo)
    if item is None:
        raise HTTPException(status_code=404, detail="Roteiro não encontrado.")
    return item


@router.get("")
async def listar(db: Banco, user: Usuario, de: date | None = None, ate: date | None = None) -> list[dict]:
    consulta = select(Roteiro).where(Roteiro.tenant_id == user.tenant_id)
    if de:
        consulta = consulta.where(Roteiro.data >= de)
    if ate:
        consulta = consulta.where(Roteiro.data <= ate)
    itens = (await db.execute(consulta)).scalars().all()
    return [_saida(i) for i in sorted(itens, key=lambda i: (i.data, i.ficha.get("hora", "")))]


@router.put("/{codigo}")
async def salvar(codigo: Codigo, dados: Ficha, db: Banco, user: Usuario) -> dict:
    ficha = dados.model_dump(mode="json")
    item = await _do_cliente(db, user, codigo)
    if item is None:
        item = Roteiro(tenant_id=user.tenant_id, codigo=codigo, status="rascunho")
        db.add(item)
    elif item.ficha != ficha:
        item.status = "rascunho"
    item.ficha = ficha
    item.data = dados.data
    await db.commit()
    return _saida(item)


@router.patch("/{codigo}/status")
async def mudar_status(codigo: Codigo, dados: NovoStatus, db: Banco, user: Usuario) -> dict:
    item = await _existente(db, user, codigo)
    item.status = dados.status
    await db.commit()
    return _saida(item)


@router.delete("/{codigo}", status_code=204)
async def apagar(codigo: Codigo, db: Banco, user: Usuario) -> Response:
    await db.delete(await _existente(db, user, codigo))
    await db.commit()
    return Response(status_code=204)
