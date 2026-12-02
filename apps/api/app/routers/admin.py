"""Painel da administradora (role "admin"): clientes, usuários, volume de trabalho e horas.

Pedido da Jessica, 02/12/2026: "um painel para administrar todos os usuários, tudo que eu precisar, medir volume de
trabalho mensal, horas gastas". Só a administradora entra; cliente comum recebe 403. Estas rotas valem para todos
os clientes de uma vez (o cabeçalho X-Cliente não muda nada aqui).

    GET    /admin/resumo?mes=AAAA-MM          volume, horas e usuários de cada cliente no mês
    GET    /admin/historico?meses=6           peças, publicações e horas mês a mês
    POST   /admin/clientes                    cliente novo (entra vazio e desligado)
    PATCH  /admin/clientes/{id}               nome, ramo, ligado/desligado
    POST   /admin/usuarios                    usuário novo; devolve a senha gerada (mostrada uma vez só)
    PATCH  /admin/usuarios/{id}               nome, e-mail, papel, cliente
    POST   /admin/usuarios/{id}/nova-senha    senha nova gerada (mostrada uma vez só)
    DELETE /admin/usuarios/{id}
    POST   /admin/horas                       lança horas de trabalho feitas fora do Orbit
    DELETE /admin/horas/{id}
"""
import re
import secrets
import unicodedata
import uuid
from datetime import date, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import ADMIN, get_current_user
from app.core.security import hash_password
from app.db import get_db
from app.models.tenant import Tenant, TenantConfig
from app.models.user import User
from app.models.uso import Atividade, HorasLancadas
from app.nicho import NICHOS
from app.services.agendamento_horario import hoje_brasilia
from app.services.painel_admin import historico, resumo_do_mes

router = APIRouter(prefix="/admin", tags=["admin"])
Banco = Annotated[AsyncSession, Depends(get_db)]
PAPEIS = ("owner", ADMIN)


async def so_administradora(user: Annotated[User, Depends(get_current_user)]) -> User:
    if user.role != ADMIN:
        raise HTTPException(status_code=403, detail="Só a administradora")
    return user


Admin = Annotated[User, Depends(so_administradora)]


def _senha() -> str:
    return secrets.token_urlsafe(12)


def _slug(texto: str) -> str:
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:90] or "cliente"


def _id(valor: str) -> uuid.UUID:
    try:
        return uuid.UUID(valor)
    except ValueError:
        raise HTTPException(status_code=404, detail="Não encontrado") from None


async def _tenant(db: AsyncSession, cliente_id: str) -> Tenant:
    t = (await db.execute(select(Tenant).where(Tenant.id == _id(cliente_id)))).scalar_one_or_none()
    if t is None:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")
    return t


async def _usuario(db: AsyncSession, usuario_id: str) -> User:
    u = (await db.execute(select(User).where(User.id == _id(usuario_id)))).scalar_one_or_none()
    if u is None:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return u


def _nicho(valor: str) -> str:
    v = valor.strip().lower()
    if v not in NICHOS:
        raise HTTPException(status_code=422, detail=f"Ramo desconhecido. Use: {', '.join(NICHOS)}")
    return v


def _papel(valor: str) -> str:
    if valor not in PAPEIS:
        raise HTTPException(status_code=422, detail="Papel deve ser owner (cliente) ou admin")
    return valor


def _mes(texto: str | None) -> date:
    if not texto:
        return hoje_brasilia().replace(day=1)
    try:
        return datetime.strptime(texto, "%Y-%m").date()
    except ValueError:
        raise HTTPException(status_code=422, detail="Mês no formato AAAA-MM") from None


def _cliente(t: Tenant) -> dict:
    return {"id": str(t.id), "nome": t.nome, "slug": t.slug, "nicho": t.nicho, "ativo": t.ativo}


def _pessoa(u: User) -> dict:
    return {"id": str(u.id), "nome": u.nome, "email": u.email, "role": u.role, "cliente_id": str(u.tenant_id)}


@router.get("/resumo")
async def ver_resumo(db: Banco, _: Admin, mes: str | None = None) -> dict:
    return {**await resumo_do_mes(db, _mes(mes)), "nichos": list(NICHOS)}


@router.get("/historico")
async def ver_historico(db: Banco, _: Admin, meses: Annotated[int, Query(ge=1, le=24)] = 6) -> list[dict]:
    return await historico(db, hoje_brasilia(), meses)


class ClienteNovo(BaseModel):
    nome: str = Field(min_length=2, max_length=200)
    nicho: str


class ClienteMuda(BaseModel):
    nome: str | None = Field(default=None, min_length=2, max_length=200)
    nicho: str | None = None
    ativo: bool | None = None


@router.post("/clientes", status_code=201)
async def criar_cliente(payload: ClienteNovo, db: Banco, _: Admin) -> dict:
    base, n = _slug(payload.nome), 1
    slug = base
    while (await db.execute(select(Tenant.id).where(Tenant.slug == slug))).first():
        n += 1
        slug = f"{base}-{n}"
    # Entra desligado: cliente ligado entra nos robôs automáticos (pauta, newsletter, radar).
    t = Tenant(nome=payload.nome.strip(), slug=slug, nicho=_nicho(payload.nicho), ativo=False)
    db.add(t)
    await db.flush()
    db.add(TenantConfig(tenant_id=t.id, voz={}, identidade_visual={}, ctas={}, regras_compliance={}, canais={}))
    await db.commit()
    return _cliente(t)


@router.patch("/clientes/{cliente_id}")
async def mudar_cliente(cliente_id: str, payload: ClienteMuda, db: Banco, _: Admin) -> dict:
    t = await _tenant(db, cliente_id)
    if payload.nome is not None:
        t.nome = payload.nome.strip()
    if payload.nicho is not None:
        t.nicho = _nicho(payload.nicho)
    if payload.ativo is not None:
        t.ativo = payload.ativo
    await db.commit()
    return _cliente(t)


class UsuarioNovo(BaseModel):
    cliente_id: str
    nome: str = Field(min_length=2, max_length=200)
    email: EmailStr
    role: str = "owner"


class UsuarioMuda(BaseModel):
    nome: str | None = Field(default=None, min_length=2, max_length=200)
    email: EmailStr | None = None
    role: str | None = None
    cliente_id: str | None = None


async def _email_livre(db: AsyncSession, email: str, menos: uuid.UUID | None = None) -> str:
    email = email.strip().lower()
    outro = (await db.execute(select(User.id).where(User.email == email))).scalar_one_or_none()
    if outro is not None and outro != menos:
        raise HTTPException(status_code=409, detail="Já existe um usuário com este e-mail")
    return email


@router.post("/usuarios", status_code=201)
async def criar_usuario(payload: UsuarioNovo, db: Banco, _: Admin) -> dict:
    t = await _tenant(db, payload.cliente_id)
    senha = _senha()
    u = User(tenant_id=t.id, nome=payload.nome.strip(), email=await _email_livre(db, payload.email),
             hashed_password=hash_password(senha), role=_papel(payload.role))
    db.add(u)
    await db.commit()
    return {"usuario": _pessoa(u), "senha": senha}


@router.patch("/usuarios/{usuario_id}")
async def mudar_usuario(usuario_id: str, payload: UsuarioMuda, db: Banco, eu: Admin) -> dict:
    u = await _usuario(db, usuario_id)
    if payload.role is not None:
        if u.id == eu.id and payload.role != ADMIN:
            raise HTTPException(status_code=422, detail="Você não pode tirar o seu próprio acesso de administradora")
        u.role = _papel(payload.role)
    if payload.nome is not None:
        u.nome = payload.nome.strip()
    if payload.email is not None:
        u.email = await _email_livre(db, payload.email, u.id)
    if payload.cliente_id is not None:
        u.tenant_id = (await _tenant(db, payload.cliente_id)).id
    await db.commit()
    return _pessoa(u)


@router.post("/usuarios/{usuario_id}/nova-senha")
async def nova_senha(usuario_id: str, db: Banco, _: Admin) -> dict:
    u = await _usuario(db, usuario_id)
    senha = _senha()
    u.hashed_password = hash_password(senha)
    await db.commit()
    return {"usuario": _pessoa(u), "senha": senha}


@router.delete("/usuarios/{usuario_id}", status_code=204)
async def apagar_usuario(usuario_id: str, db: Banco, eu: Admin) -> None:
    u = await _usuario(db, usuario_id)
    if u.id == eu.id:
        raise HTTPException(status_code=422, detail="Você não pode apagar o seu próprio usuário")
    await db.execute(delete(Atividade).where(Atividade.user_id == u.id))
    await db.delete(u)
    await db.commit()


class HorasIn(BaseModel):
    cliente_id: str
    data: date
    minutos: int = Field(gt=0, le=24 * 60)
    descricao: str = Field(min_length=2, max_length=300)


@router.post("/horas", status_code=201)
async def lancar_horas(payload: HorasIn, db: Banco, eu: Admin) -> dict:
    t = await _tenant(db, payload.cliente_id)
    h = HorasLancadas(tenant_id=t.id, data=payload.data, minutos=payload.minutos,
                      descricao=payload.descricao.strip(), quem=eu.nome)
    db.add(h)
    await db.commit()
    return {"id": str(h.id), "cliente_id": str(t.id), "data": h.data.isoformat(), "minutos": h.minutos,
            "descricao": h.descricao, "quem": h.quem}


@router.delete("/horas/{horas_id}", status_code=204)
async def apagar_horas(horas_id: str, db: Banco, _: Admin) -> None:
    h = (await db.execute(select(HorasLancadas).where(HorasLancadas.id == _id(horas_id)))).scalar_one_or_none()
    if h is None:
        raise HTTPException(status_code=404, detail="Lançamento não encontrado")
    await db.delete(h)
    await db.commit()
