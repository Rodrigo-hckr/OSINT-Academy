from fastapi import Response, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime

from models.models import User
from services.security import (
    verify_password, create_access_token, create_refresh_token, decode_token
)
from services.redis_client import set_refresh_token, get_refresh_token, delete_refresh_token
from schemas.schemas import LoginRequest, TokenResponse, UserOut
from config import settings

COOKIE_NAME = "refresh_token"
COOKIE_OPTS = dict(
    httponly=True,
    secure=settings.environment == "production",
    samesite="strict",
    max_age=settings.refresh_token_expire_days * 86400,
    path="/auth",
)


async def login(payload: LoginRequest, db: AsyncSession, response: Response) -> TokenResponse:
    result = await db.execute(
        select(User).where(User.email == payload.email.lower())
    )
    user: User | None = result.scalar_one_or_none()

    # Comparación de tiempo constante — evitar timing attacks
    if not user or not verify_password(payload.password, user.hashed_pw):
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="Cuenta desactivada")

    token_data = {"sub": user.id, "role": user.role.value}
    access_token   = create_access_token(token_data)
    refresh_token  = create_refresh_token(token_data)

    # Guardar refresh token en Redis (revocable)
    await set_refresh_token(user.id, refresh_token)

    # Enviar refresh token como cookie httpOnly
    response.set_cookie(value=refresh_token, key=COOKIE_NAME, **COOKIE_OPTS)

    return TokenResponse(access_token=access_token, user=UserOut.model_validate(user))


async def refresh(refresh_token: str | None, response: Response, db: AsyncSession) -> TokenResponse:
    if not refresh_token:
        raise HTTPException(status_code=401, detail="Sin refresh token")

    payload = decode_token(refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Token inválido")

    user_id = payload.get("sub")

    # Verificar que el token en Redis coincide (permite revocación)
    stored = await get_refresh_token(user_id)
    if stored != refresh_token:
        raise HTTPException(status_code=401, detail="Token revocado")

    result = await db.execute(select(User).where(User.id == user_id))
    user: User | None = result.scalar_one_or_none()
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="Usuario no encontrado")

    # Rotar refresh token (refresh token rotation)
    token_data    = {"sub": user.id, "role": user.role.value}
    new_access    = create_access_token(token_data)
    new_refresh   = create_refresh_token(token_data)
    await set_refresh_token(user.id, new_refresh)
    response.set_cookie(value=new_refresh, key=COOKIE_NAME, **COOKIE_OPTS)

    return TokenResponse(access_token=new_access, user=UserOut.model_validate(user))


async def logout(user_id: str, response: Response):
    await delete_refresh_token(user_id)
    response.delete_cookie(COOKIE_NAME, path="/auth")
    return {"detail": "Sesión cerrada"}
