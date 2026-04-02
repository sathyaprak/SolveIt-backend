from fastapi import HTTPException, status

from app.repositories.user_repo import UserRepository
from app.core.security import (
    hash_password, verify_password,
    create_access_token, create_refresh_token,
)
from app.schemas.user_schema import (
    UserRegisterSchema, UserLoginSchema,
    UserUpdateSchema, ChangePasswordSchema,
)

class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    # ── Auth ─────────────────────────────────────────────────────────────────

    async def register(self, data: UserRegisterSchema) -> dict:
        if await self.repo.email_exists(data.email):
            raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered.")
        if await self.repo.username_exists(data.username):
            raise HTTPException(status.HTTP_409_CONFLICT, "Username already taken.")

        hashed = hash_password(data.password)
        user = await self.repo.create(data.username, data.email, hashed)
        return user
    

    async def login(self, data: UserLoginSchema) -> dict:
        doc = await self.repo.find_by_email(data.email)
        if not doc or not verify_password(data.password, doc["password"]):
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password.")
        if not doc.get("is_active", True):
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Account is deactivated.")

        user_id = str(doc["_id"])
        return {
            "access_token":  create_access_token(user_id),
            "refresh_token": create_refresh_token(user_id),
            "token_type":    "bearer",
        }

        if data.email == "test@gmail.com" and data.password == "123456":
            token = create_access_token({"sub": data.email})
            return {
                "access_token": token,
                "token_type": "bearer"
            }
        raise HTTPException(status_code=401, detail="Invalid credentials")

        user_service = UserService()
            #── User CRUD ─────────────────────────────────────────────────────────────
    async def get_user(self, user_id: str) -> dict:
        user = await self.repo.find_by_id(user_id)
        if not user:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found.")
        return user

    async def update_user(self, user_id: str, data: UserUpdateSchema) -> dict:
        fields = data.model_dump(exclude_none=True)
        if not fields:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "No fields to update.")

        if "email" in fields and await self.repo.email_exists(fields["email"]):
            raise HTTPException(status.HTTP_409_CONFLICT, "Email already in use.")
        if "username" in fields and await self.repo.username_exists(fields["username"]):
            raise HTTPException(status.HTTP_409_CONFLICT, "Username already taken.")

        updated = await self.repo.update(user_id, fields)
        if not updated:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found.")
        return updated

    async def change_password(self, user_id: str, data: ChangePasswordSchema) -> dict:
        user = await self.repo.find_by_id(user_id)
        if not user:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found.")

        doc = await self.repo.find_by_email(user["email"])
        if not doc or not verify_password(data.current_password, doc["password"]):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Current password is incorrect.")

        hashed = hash_password(data.new_password)
        await self.repo.update(user_id, {"password": hashed})
        return {"message": "Password updated successfully."}

    async def delete_user(self, user_id: str) -> dict:
        deleted = await self.repo.delete(user_id)
        if not deleted:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found.")
        return {"message": "Account deleted."}
