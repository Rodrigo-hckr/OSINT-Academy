from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from models.database import get_db
from middlewares.deps import get_current_user
from models.models import User
from schemas.schemas import ModuleOut, ProgressOut
from controllers import modules_controller

router = APIRouter()


@router.get("", response_model=list[ModuleOut])
async def list_modules(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await modules_controller.list_modules(user, db)


@router.get("/{slug}", response_model=ModuleOut)
async def get_module(
    slug: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await modules_controller.get_module(slug, user, db)


@router.get("/{module_id}/progress", response_model=ProgressOut)
async def get_progress(
    module_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await modules_controller.get_progress(module_id, user, db)
