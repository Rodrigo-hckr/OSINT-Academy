from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from models.database import get_db
from middlewares.deps import get_current_user
from models.models import User
from schemas.schemas import LeaderboardOut, LeaderboardEntry

router = APIRouter()


@router.get("", response_model=LeaderboardOut)
async def get_leaderboard(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, le=50),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Total de usuarios activos
    count_result = await db.execute(
        select(func.count()).where(User.is_active == True)
    )
    total = count_result.scalar_one()

    # Usuarios ordenados por XP
    offset = (page - 1) * size
    result = await db.execute(
        select(User)
        .where(User.is_active == True)
        .order_by(User.xp.desc())
        .offset(offset)
        .limit(size)
    )
    users = result.scalars().all()

    entries = [
        LeaderboardEntry(
            rank=offset + i + 1,
            user_id=u.id,
            username=u.username,
            xp=u.xp,
            role=u.role.value,
            badge_count=0,  # expandible con tabla de badges
        )
        for i, u in enumerate(users)
    ]

    return LeaderboardOut(
        items=entries,
        total=total,
        page=page,
        size=size,
        pages=-(-total // size),  # ceil division
    )
