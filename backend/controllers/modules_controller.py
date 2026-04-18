from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException

from models.models import Module, UserProgress, Role, User

ROLE_RANK = {Role.guest: 0, Role.student: 1, Role.admin: 2}


async def list_modules(user: User, db: AsyncSession) -> list[Module]:
    result = await db.execute(
        select(Module)
        .where(Module.is_published == True)
        .order_by(Module.order)
    )
    modules = result.scalars().all()
    # Filtrar por rol mínimo requerido
    return [m for m in modules if ROLE_RANK[user.role] >= ROLE_RANK[m.required_role]]


async def get_module(slug: str, user: User, db: AsyncSession) -> Module:
    result = await db.execute(select(Module).where(Module.slug == slug))
    module = result.scalar_one_or_none()
    if not module or not module.is_published:
        raise HTTPException(status_code=404, detail="Módulo no encontrado")
    if ROLE_RANK[user.role] < ROLE_RANK[module.required_role]:
        raise HTTPException(status_code=403, detail="Acceso denegado")
    return module


async def get_progress(module_id: str, user: User, db: AsyncSession) -> UserProgress:
    result = await db.execute(
        select(UserProgress)
        .where(UserProgress.user_id == user.id, UserProgress.module_id == module_id)
    )
    progress = result.scalar_one_or_none()
    if not progress:
        # Crear registro de progreso vacío
        progress = UserProgress(
            user_id=user.id,
            module_id=module_id,
            percent_complete=0,
            best_score=0,
            attempts=0,
        )
        db.add(progress)
        await db.commit()
        await db.refresh(progress)
    return progress
