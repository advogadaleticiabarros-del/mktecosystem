"""Tela Desempenho: todos os canais numa visão só (dados das coletas diárias, sem chamar API externa)."""
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.db import get_db
from app.models.user import User
from app.services.desempenho import capas_dos_posts, montar_desempenho

router = APIRouter(prefix="/desempenho", tags=["desempenho"])


@router.get("")
async def desempenho(db: Annotated[AsyncSession, Depends(get_db)],
                     user: Annotated[User, Depends(get_current_user)]) -> dict:
    return await montar_desempenho(db, user.tenant_id)


@router.get("/capas")
async def capas(db: Annotated[AsyncSession, Depends(get_db)], user: Annotated[User, Depends(get_current_user)],
                ids: Annotated[str, Query(max_length=400)] = "") -> dict:
    """Capas dos posts do Instagram (o carrossel dos mais vistos). Pedidas à parte para não atrasar a tela."""
    from app.core.crypto import decrypt_token
    from app.integrations.social.instagram_api import InstagramAPI
    from app.models.social_connection import SocialConnection

    lista = [i for i in ids.split(",") if i.isdigit()][:10]
    conexao = (await db.execute(select(SocialConnection).where(
        SocialConnection.tenant_id == user.tenant_id, SocialConnection.plataforma == "instagram",
        SocialConnection.status == "ativo"))).scalars().first()
    leitor = InstagramAPI(decrypt_token(conexao.access_token_encrypted)) if conexao else None
    return await capas_dos_posts(leitor, lista)
