from fastapi import APIRouter
from app.api.v1 import auth_routes, user_routes

router = APIRouter(prefix="/api/v1")

router.include_router(auth_routes.router)
router.include_router(user_routes.router)
