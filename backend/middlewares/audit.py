import hashlib
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from models.database import AsyncSessionLocal
from models.models import AuditLog

SKIP_AUDIT  = {"/health", "/docs", "/openapi.json"}
AUDIT_METHODS = {"POST", "PUT", "DELETE"}


class AuditMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)

        path = request.url.path
        if request.method not in AUDIT_METHODS or path in SKIP_AUDIT:
            return response

        # Hash de IP — nunca guardar la IP en texto plano
        client_ip = request.client.host if request.client else "unknown"
        ip_hash = hashlib.sha256(client_ip.encode()).hexdigest()[:16]

        user_id = getattr(request.state, "user_id", None)
        action  = f"{request.method} {path} → {response.status_code}"

        try:
            async with AsyncSessionLocal() as session:
                log = AuditLog(user_id=user_id, action=action, ip_hash=ip_hash)
                session.add(log)
                await session.commit()
        except Exception:
            pass  # El audit log nunca debe romper el flujo principal

        return response
