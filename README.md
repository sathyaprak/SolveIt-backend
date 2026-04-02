# FastAPI Backend

Production-ready FastAPI backend with MongoDB, JWT auth, Pydantic v2, and Docker.

## Stack
- **Framework**: FastAPI + Uvicorn
- **Database**: MongoDB Atlas (async via Motor)
- **Auth**: JWT (access + refresh tokens) + bcrypt
- **Validation**: Pydantic v2
- **Tests**: pytest + pytest-asyncio

---

## Structure
```
backend/
├── app/
│   ├── main.py              ← App factory, lifespan, middleware
│   ├── api/
│   │   ├── routes.py        ← Main router (includes all v1 routers)
│   │   └── v1/
│   │       ├── auth_routes.py   POST /register, POST /login
│   │       └── user_routes.py   GET/PATCH/DELETE /users/me
│   ├── core/
│   │   ├── config.py        ← Pydantic settings from .env
│   │   ├── database.py      ← Motor async MongoDB client
│   │   └── security.py      ← JWT encode/decode, password hash
│   ├── models/
│   │   └── user_model.py    ← MongoDB document structure
│   ├── schemas/
│   │   └── user_schema.py   ← Pydantic request/response models
│   ├── services/
│   │   └── user_service.py  ← Business logic (calls repository)
│   ├── repositories/
│   │   └── user_repo.py     ← All DB queries (no logic here)
│   ├── middlewares/
│   │   └── auth_middleware.py ← Request logging + rate limiter
│   └── utils/
│       └── helpers.py       ← Pagination, validation, etc.
└── tests/
    └── test_user.py
```

---

## Local Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env → add your MONGO_URI and JWT_SECRET_KEY

uvicorn app.main:app --reload --port 8000
```

API docs at: http://localhost:8000/docs  
Health check: http://localhost:8000/api/health

---

## API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET    | `/api/health` | No | Health check |
| POST   | `/api/v1/auth/register` | No | Register new user |
| POST   | `/api/v1/auth/login` | No | Login → JWT tokens |
| GET    | `/api/v1/users/me` | ✓ | Get my profile |
| PATCH  | `/api/v1/users/me` | ✓ | Update my profile |
| POST   | `/api/v1/users/me/change-password` | ✓ | Change password |
| DELETE | `/api/v1/users/me` | ✓ | Delete my account |

---

## Tests

```bash
pytest tests/ -v
```

---

## Deploy (Render)

Add to `render.yaml` at repo root:
```yaml
services:
  - type: web
    name: my-api
    runtime: docker
    rootDir: backend
    dockerfilePath: ./Dockerfile
    healthCheckPath: /api/health
    envVars:
      - key: MONGO_URI
        sync: false
      - key: JWT_SECRET_KEY
        generateValue: true
      - key: ENVIRONMENT
        value: production
      - key: FRONTEND_URL
        sync: false
```
