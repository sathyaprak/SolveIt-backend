from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from app.core.config import get_settings

settings = get_settings()

class Database:
    client: AsyncIOMotorClient = None
    db: AsyncIOMotorDatabase = None


db_instance = Database()


async def connect_db() -> None:
    """Open MongoDB connection — called on app startup."""
    db_instance.client = AsyncIOMotorClient(
        settings.MONGO_URI,
        serverSelectionTimeoutMS=5000,
    )
    db_instance.db = db_instance.client[settings.MONGO_DB_NAME]
    # Verify connection
    await db_instance.client.admin.command("ping")
    print(f"✅ MongoDB connected → {settings.MONGO_DB_NAME}")


async def close_db() -> None:
    """Close MongoDB connection — called on app shutdown."""
    if db_instance.client:
        db_instance.client.close()
        print("🔌 MongoDB connection closed.")


def get_db() -> AsyncIOMotorDatabase:
    """Dependency — inject into routes/repos."""
    return db_instance.db
