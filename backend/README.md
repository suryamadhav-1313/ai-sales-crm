# AI CRM Backend

Enterprise-grade AI CRM backend for small businesses, built with FastAPI,
SQLAlchemy 2.0 (async), Alembic, and Pydantic v2.

## Layout

```
backend/
├── alembic/        # migrations
├── app/
│   ├── main.py     # app factory + entrypoint (uvicorn app.main:app)
│   ├── core/       # config, database, logging, exceptions, security
│   ├── models/     # SQLAlchemy 2.0 models
│   ├── schemas/    # Pydantic v2 request/response models
│   ├── repositories/  # Repository pattern (data access)
│   ├── services/   # Business logic
│   ├── auth/       # JWT + RBAC
│   ├── middleware/ # HTTP middleware
│   ├── utils/      # Helpers
│   └── api/        # FastAPI routers (v1)
└── tests/
```

## Quick start

```bash
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
# GET /api/v1/health
```

## Migrations

```bash
alembic revision --autogenerate -m "init"
alembic upgrade head
```
