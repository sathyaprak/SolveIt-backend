from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.database import get_db
from app.core.security import get_current_user_id
from app.repositories.user_repo import UserRepository
from app.services.user_service import UserService
from app.schemas.user_schema import (
    UserResponseSchema, UserUpdateSchema,
    ChangePasswordSchema, MessageSchema,
)

router = APIRouter(prefix="/users", tags=["Users"])


def get_service(db: AsyncIOMotorDatabase = Depends(get_db)) -> UserService:
    return UserService(UserRepository(db))


@router.get(
    "/me",
    response_model=UserResponseSchema,
    summary="Get current user profile",
)
async def get_me(
    user_id: str = Depends(get_current_user_id),
    service: UserService = Depends(get_service),
):
    return await service.get_user(user_id)


@router.patch(
    "/me",
    response_model=UserResponseSchema,
    summary="Update current user profile",
)
async def update_me(
    data: UserUpdateSchema,
    user_id: str = Depends(get_current_user_id),
    service: UserService = Depends(get_service),
):
    return await service.update_user(user_id, data)


@router.post(
    "/me/change-password",
    response_model=MessageSchema,
    summary="Change current user password",
)
async def change_password(
    data: ChangePasswordSchema,
    user_id: str = Depends(get_current_user_id),
    service: UserService = Depends(get_service),
):
    return await service.change_password(user_id, data)


@router.delete(
    "/me",
    response_model=MessageSchema,
    summary="Delete current user account",
)
async def delete_me(
    user_id: str = Depends(get_current_user_id),
    service: UserService = Depends(get_service),
):
    return await service.delete_user(user_id)
