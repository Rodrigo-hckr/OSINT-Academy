from fastapi import APIRouter, Depends, Request, Response, Cookie
from sqlalchemy.ext.asyncio import AsyncSession
from slowapi import Limiter
from slowapi.util import get_remote_address

from models.database import get_db
from middlewares.deps import get_current_user
from models.models import User
from schemas.schemas import LoginRequest, TokenResponse, UserOut
from controllers import auth_controller

router  = APIRouter()
limiter = Limiter(key_func=get_remote_address)


@router.post("/login", response_model=TokenResponse)
@limiter.limit("10/minute")
async def login(
    request: Request,
    payload: LoginRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    return await auth_controller.login(payload, db, response)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(
    response: Response,
    db: AsyncSession = Depends(get_db),
    refresh_token: str | None = Cookie(default=None, alias="refresh_token"),
):
    return await auth_controller.refresh(refresh_token, response, db)


@router.post("/logout")
async def logout(
    response: Response,
    user: User = Depends(get_current_user),
):
    return await auth_controller.logout(user.id, response)


@router.get("/me", response_model=UserOut)
async def me(user: User = Depends(get_current_user)):
    return user
