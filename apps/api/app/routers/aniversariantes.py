"""Aniversariantes da conta (pedido da Jessica, 09/12/2026): equipe, empresa, clientes e parceiros.
Cada cliente do Orbit vê e mexe só nos seus (`user.tenant_id`, que já respeita o seletor da administradora)."""
import uuid
from datetime import date
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.db import get_db
from app.models.aniversariante import Aniversariante
from app.models.user import User
from app.services.agendamento_horario import hoje_brasilia
from app.services.aniversarios import completa, data_valida, ler_lote, proxima_data

router = APIRouter(prefix="/aniversariantes", tags=["aniversariantes"])

Categoria = Literal["equipe", "empresa", "cliente", "parceiro", "outro"]


class AniversarianteIn(BaseModel):
    nome: str = Field(min_length=1, max_length=200)
    categoria: Categoria = "outro"
    dia: int = Field(ge=1, le=31)
    mes: int = Field(ge=1, le=12)
    ano: int | None = Field(default=None, ge=1850, le=2100)
    telefone: str = Field(default="", max_length=40)
    email: str = Field(default="", max_length=320)
    observacao: str = Field(default="", max_length=500)

    @model_validator(mode="after")
    def _data_existe(self):
        if not data_valida(self.dia, self.mes):
            raise ValueError(f"A data {self.dia:02d}/{self.mes:02d} não existe.")
        self.nome = self.nome.strip()
        return self


class ImportarIn(BaseModel):
    texto: str = Field(max_length=200_000)


def _saida(a: Aniversariante, hoje: date) -> dict:
    proxima = proxima_data(a.dia, a.mes, hoje)
    return {
        "id": str(a.id),
        "nome": a.nome,
        "categoria": a.categoria,
        "dia": a.dia,
        "mes": a.mes,
        "ano": a.ano,
        "telefone": a.telefone,
        "email": a.email,
        "observacao": a.observacao,
        "proxima": proxima.isoformat(),
        "dias": (proxima - hoje).days,
        "completa": completa(a.ano, proxima),
    }


async def _do_cliente(db: AsyncSession, user: User, id_: uuid.UUID) -> Aniversariante:
    a = await db.get(Aniversariante, id_)
    if a is None or a.tenant_id != user.tenant_id:
        raise HTTPException(status_code=404, detail="Aniversariante não encontrado.")
    return a


@router.get("")
async def listar(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    categoria: Annotated[Categoria | None, Query()] = None,
):
    consulta = select(Aniversariante).where(Aniversariante.tenant_id == user.tenant_id)
    if categoria:
        consulta = consulta.where(Aniversariante.categoria == categoria)
    hoje = hoje_brasilia()
    itens = [_saida(a, hoje) for a in (await db.execute(consulta)).scalars()]
    return sorted(itens, key=lambda p: (p["dias"], p["nome"].lower()))


@router.post("", status_code=201)
async def criar(
    dados: AniversarianteIn,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    a = Aniversariante(tenant_id=user.tenant_id, **dados.model_dump())
    db.add(a)
    await db.commit()
    return _saida(a, hoje_brasilia())


@router.put("/{id_}")
async def editar(
    id_: uuid.UUID,
    dados: AniversarianteIn,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    a = await _do_cliente(db, user, id_)
    for campo, valor in dados.model_dump().items():
        setattr(a, campo, valor)
    await db.commit()
    return _saida(a, hoje_brasilia())


@router.delete("/{id_}", status_code=204)
async def apagar(
    id_: uuid.UUID,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    a = await _do_cliente(db, user, id_)
    await db.delete(a)
    await db.commit()
    return Response(status_code=204)


@router.post("/importar")
async def importar(
    dados: ImportarIn,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Lista colada (uma pessoa por linha). Quem já existe (mesmo nome e mesma data) não entra de novo."""
    itens, erros = ler_lote(dados.texto)
    existentes = (await db.execute(
        select(Aniversariante.nome, Aniversariante.dia, Aniversariante.mes).where(Aniversariante.tenant_id == user.tenant_id)
    )).all()
    vistos = {(n.strip().lower(), d, m) for n, d, m in existentes}
    criados = repetidos = 0
    for item in itens:
        chave = (item["nome"].lower(), item["dia"], item["mes"])
        if chave in vistos:
            repetidos += 1
            continue
        vistos.add(chave)
        db.add(Aniversariante(tenant_id=user.tenant_id, **item))
        criados += 1
    await db.commit()
    return {"criados": criados, "repetidos": repetidos, "erros": erros}
