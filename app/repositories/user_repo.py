from typing import Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId

from app.models.user_model import UserModel


class UserRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.col = db[UserModel.collection_name]

    async def create(self, username: str, email: str, hashed_password: str) -> dict:
        doc = UserModel.new(username, email, hashed_password)
        result = await self.col.insert_one(doc)
        doc["_id"] = result.inserted_id
        return UserModel.serialize(doc)

    async def find_by_id(self, user_id: str) -> Optional[dict]:
        oid = UserModel.to_object_id(user_id)
        if not oid:
            return None
        doc = await self.col.find_one({"_id": oid})
        return UserModel.serialize(doc) if doc else None

    async def find_by_email(self, email: str) -> Optional[dict]:
        return await self.col.find_one({"email": email.lower().strip()})

    async def find_by_username(self, username: str) -> Optional[dict]:
        return await self.col.find_one({"username": username})

    async def update(self, user_id: str, fields: dict) -> Optional[dict]:
        from datetime import datetime, timezone
        oid = UserModel.to_object_id(user_id)
        if not oid:
            return None
        fields["updated_at"] = datetime.now(timezone.utc)
        await self.col.update_one({"_id": oid}, {"$set": fields})
        return await self.find_by_id(user_id)

    async def delete(self, user_id: str) -> bool:
        oid = UserModel.to_object_id(user_id)
        if not oid:
            return False
        result = await self.col.delete_one({"_id": oid})
        return result.deleted_count > 0

    async def email_exists(self, email: str) -> bool:
        return bool(await self.col.find_one({"email": email.lower().strip()}, {"_id": 1}))

    async def username_exists(self, username: str) -> bool:
        return bool(await self.col.find_one({"username": username}, {"_id": 1}))

    async def ensure_indexes(self) -> None:
        """Call once at startup."""
        await self.col.create_index("email",    unique=True)
        await self.col.create_index("username", unique=True)
