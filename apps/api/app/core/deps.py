import uuid
from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_access_token
from app.db import get_db
from app.models.tenant import Tenant
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

ADMIN = "admin"


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
    x_cliente: Annotated[str | None, Header()] = None,
) -> User:
    """O usuário do token. A administradora (role "admin") escolhe o cliente pelo cabeçalho `X-Cliente` (id do
    tenant): o usuário devolvido passa a ter o `tenant_id` desse cliente, e todas as rotas trabalham nele.
    Cliente comum que pede outra conta recebe 403."""
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    user_id = decode_access_token(token)
    if user_id is None:
        raise credentials_error

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        raise credentials_error

    if x_cliente and x_cliente != str(user.tenant_id):
        if user.role != ADMIN:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sem acesso a este cliente")
        try:
            alvo = uuid.UUID(x_cliente)
        except ValueError:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cliente não encontrado") from None
        if (await db.execute(select(Tenant.id).where(Tenant.id == alvo))).scalar_one_or_none() is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cliente não encontrado")
        # Fora da sessão: a troca de cliente vale só neste pedido e nunca é gravada no banco.
        db.expunge(user)
        user.tenant_id = alvo
    return user
