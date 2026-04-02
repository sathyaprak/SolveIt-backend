from datetime import datetime, timezone
from typing import Optional
from bson import ObjectId


class UserModel:
    """
    Represents a user document in MongoDB.
    Not an ORM — just a plain dataclass-style helper.
    """
    collection_name = "users"

    @staticmethod
    def new(username: str, email: str, hashed_password: str) -> dict:
        return {
            "username": username,
            "email": email.lower().strip(),
            "password": hashed_password,
            "is_active": True,
            "is_verified": False,
            "reputation": 0,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        }

    @staticmethod
    def serialize(doc: dict) -> dict:
        """Convert MongoDB document → JSON-safe dict."""
        if not doc:
            return {}
        doc["id"] = str(doc.pop("_id", ""))
        doc.pop("password", None)   # never expose hashed password
        return doc

    @staticmethod
    def to_object_id(id_str: str) -> Optional[ObjectId]:
        try:
            return ObjectId(id_str)
        except Exception:
            return None
