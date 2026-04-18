# OSINT Academy — Plataforma Educativa de Ciberseguridad

Stack: React 18 + Vite + FastAPI + PostgreSQL + Redis + Docker

## Inicio rápido

```bash
cp .env.example .env          # configurar variables
docker compose up --build     # levantar todo
```

Frontend: http://localhost:5173  
Backend API: http://localhost:8000  
Docs API: http://localhost:8000/docs

## Estructura

```
osint-academy/
├── frontend/          React + Vite + Zustand + TailwindCSS
├── backend/           FastAPI + SQLAlchemy + Redis
├── shared/            Tipos y utilidades compartidas
├── docker-compose.yml
└── .env.example
```

## Usuarios de prueba

| Email              | Password   | Rol     |
|--------------------|------------|---------|
| admin@osint.dev    | Admin123!  | admin   |
| student@osint.dev  | Student1!  | student |
| guest@osint.dev    | Guest123!  | guest   |

## Seguridad implementada

- JWT access token en memoria + refresh token en cookie httpOnly
- Rate limiting por IP y por usuario (Redis)
- CSP estricta + DOMPurify para inputs
- RBAC: admin / student / guest
- Sandbox de simulaciones sin tráfico real
- Audit log sin datos sensibles
- HTTPS via Nginx + Certbot
