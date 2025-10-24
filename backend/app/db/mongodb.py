from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings

class Database:
    client: AsyncIOMotorClient = None

db = Database()

async def get_database() -> AsyncIOMotorClient:
    """
    Get MongoDB database instance
    """
    if not db.client:
        db.client = AsyncIOMotorClient(settings.MONGODB_URL)
    return db.client[settings.MONGODB_NAME]

async def close_mongo_connection():
    """
    Close MongoDB connection
    """
    if db.client:
        db.client.close()