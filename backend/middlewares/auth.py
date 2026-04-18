from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from services.security import decode_token

# Rutas que NO requieren token
PUBLIC_PATHS = {
    "/auth/login",
    "/auth/refresh",
    "/health",
    "/docs",
    "/openapi.json",
}


class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        path = request.url.path

        # Dejar pasar rutas públicas y OPTIONS (preflight CORS)
        if request.method == "OPTIONS" or path in PUBLIC_PATHS:
            return await call_next(request)

        # Extraer token del header Authorization
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return JSONResponse(
                status_code=401,
                content={"detail": "Token requerido"},
            )

        token = auth_header.removeprefix("Bearer ").strip()
        payload = decode_token(token)

        if not payload or payload.get("type") != "access":
            return JSONResponse(
                status_code=401,
                content={"detail": "Token inválido o expirado"},
            )

        # Inyectar datos del usuario en el estado del request
        request.state.user_id = payload.get("sub")
        request.state.role    = payload.get("role", "guest")

        return await call_next(request)
