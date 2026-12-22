import uuid
from typing import Annotated

from fastapi import Depends, Header, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import inspect as sa_inspect, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_access_token
from app.db import get_db
from app.models.tenant import Tenant
from app.models.user import User
from app.services.licenca_satelis import bloqueio_de_gravacao
from app.services.uso import registrar_uso

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

ADMIN = "admin"


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
    request: Request,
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
        alvo_id = alvo
    else:
        alvo_id = user.tenant_id

    # Satelis Central: cliente bloqueado lá fica só para consulta (a administradora continua livre)
    aviso = bloqueio_de_gravacao(alvo_id, user.role, request.method)
    if aviso:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=aviso)

    # Tempo de uso por cliente (painel da administradora). Gravado antes de tirar o usuário da sessão.
    dono = user.tenant_id
    if not request.url.path.startswith("/admin"):  # o painel da administradora não conta como trabalho no cliente
        await registrar_uso(db, user.id, alvo_id, request.headers.get("user-agent"))
    if sa_inspect(user).expired_attributes:  # uma falha ao gravar desfaz a sessão e expira o usuário
        await db.refresh(user)
    if alvo_id != dono:
        # Fora da sessão: a troca de cliente vale só neste pedido e nunca é gravada no banco.
        db.expunge(user)
        user.tenant_id = alvo_id
    return user
