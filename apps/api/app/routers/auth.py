from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import ADMIN, get_current_user
from app.core.security import create_access_token, hash_password, verify_password
from app.db import get_db
from app.models.tenant import Tenant
from app.models.user import User
from app.schemas.auth import LoginRequest, TokenResponse, TrocarSenhaRequest

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
async def login(
    payload: LoginRequest, db: Annotated[AsyncSession, Depends(get_db)]
) -> TokenResponse:
    result = await db.execute(select(User).where(User.email == payload.email))
    user = result.scalar_one_or_none()
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_access_token(user.id)
    return TokenResponse(access_token=token)


@router.post("/trocar-senha", status_code=status.HTTP_200_OK)
async def trocar_senha(
    payload: TrocarSenhaRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> dict[str, str]:
    # Relido do banco: a administradora vendo outro cliente recebe um usuário fora da sessão (core/deps.py).
    user = (await db.execute(select(User).where(User.id == current_user.id))).scalar_one()
    if not verify_password(payload.senha_atual, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Senha atual incorreta")

    user.hashed_password = hash_password(payload.senha_nova)
    await db.commit()
    return {"status": "ok"}


def _cliente(t: Tenant) -> dict:
    return {"id": str(t.id), "nome": t.nome, "slug": t.slug, "nicho": t.nicho, "ativo": t.ativo}


@router.get("/eu")
async def eu(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> dict:
    """Quem entrou, o cliente em uso e, para a administradora, todos os clientes (seletor do menu)."""
    admin = current_user.role == ADMIN
    atual = (await db.execute(select(Tenant).where(Tenant.id == current_user.tenant_id))).scalar_one()
    todos = (await db.execute(select(Tenant).order_by(Tenant.nome))).scalars().all() if admin else [atual]
    from app.models.tenant import TenantConfig

    cfg = (await db.execute(select(TenantConfig).where(TenantConfig.tenant_id == atual.id))).scalar_one_or_none()
    areas = list(((cfg.voz if cfg else None) or {}).get("areas") or [])
    return {"nome": current_user.nome, "email": current_user.email, "admin": admin,
            "cliente": {**_cliente(atual), "areas": areas}, "clientes": [_cliente(t) for t in todos]}
