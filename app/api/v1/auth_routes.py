from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.dependencies.auth import get_current_user
from app.core.database import get_db
from app.repositories.user_repo import UserRepository
from app.schemas.user_schema import (
    TokenSchema,
    UserLoginSchema,
    UserRegisterSchema,
    UserResponseSchema,
)
from app.services.user_service import UserService
router = APIRouter()

@router.get("/me")
async def get_me(user = Depends(get_current_user)):
    return {
        "message": "Protected route working",
        "user": user
    }
router = APIRouter(prefix="/auth", tags=["Auth"])


def get_service(db: AsyncIOMotorDatabase = Depends(get_db)) -> UserService:
    return UserService(UserRepository(db))


@router.post(
    "/register",
    response_model=UserResponseSchema,
    status_code=201,
    summary="Register a new user",
)
async def register(
    data: UserRegisterSchema,
    service: UserService = Depends(get_service),
):
    return await service.register(data)


@router.post(
    "/login",
    response_model=TokenSchema,
    summary="Login and receive JWT tokens",
)
async def login(
    data: UserLoginSchema,
    service: UserService = Depends(get_service),
):
    return await service.login(data)
