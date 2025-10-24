"""
Database initialization and helpers for MongoDB, with optional Redis caching.

Redis is optional: if the package or server isn't available, startup continues
without caching rather than failing.
"""
from typing import Optional, Any
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase, AsyncIOMotorGridFSBucket
try:
    import redis.asyncio as redis  # type: ignore
except Exception:  # pragma: no cover - optional dependency
    redis = None  # type: ignore

from app.core.config import settings

# Global database instances
mongodb_client: Optional[AsyncIOMotorClient] = None
mongodb_db: Optional[AsyncIOMotorDatabase] = None
mongodb_gridfs: Optional[AsyncIOMotorGridFSBucket] = None
redis_client: Optional[Any] = None

async def init_db():
    """Initialize MongoDB and Redis databases"""
    global mongodb_client, mongodb_db, mongodb_gridfs, redis_client
    
    try:
        # Initialize MongoDB
        mongodb_client = AsyncIOMotorClient(settings.MONGODB_URL)
        mongodb_db = mongodb_client[settings.MONGODB_NAME]  # Use MONGODB_NAME instead of MONGODB_DB
        mongodb_gridfs = AsyncIOMotorGridFSBucket(mongodb_db)
        
        # Test MongoDB connection
        await mongodb_client.admin.command('ping')
        print("✅ MongoDB connected successfully")
        
        # Initialize Redis for caching (optional)
        try:
            if redis is not None:
                redis_client = redis.from_url(settings.REDIS_URL)  # type: ignore[attr-defined]
                await redis_client.ping()
                print("✅ Redis connected successfully")
            else:
                print("📝 Redis package not installed - continuing without caching...")
        except Exception as redis_error:
            print(f"⚠️ Redis connection failed (optional): {redis_error}")
            print("📝 Continuing without Redis caching...")
        
        # Create indexes for MongoDB collections
        await create_indexes()
        print("✅ MongoDB indexes created successfully")
        
    except Exception as e:
        print(f"❌ Database initialization error: {e}")
        raise

async def create_indexes():
    """Create necessary indexes for MongoDB collections"""
    if mongodb_db is None:
        return
    
    # Users collection indexes
    await mongodb_db.users.create_index("email", unique=True)
    await mongodb_db.users.create_index("username", unique=True)
    
    # DPR documents collection indexes
    await mongodb_db.dpr_documents.create_index("uploaded_by")
    await mongodb_db.dpr_documents.create_index("status")
    await mongodb_db.dpr_documents.create_index("created_at")
    await mongodb_db.dpr_documents.create_index("project_type")
    await mongodb_db.dpr_documents.create_index("state")
    
    # Analysis collection indexes
    await mongodb_db.dpr_analysis.create_index("document_id", unique=True)
    await mongodb_db.dpr_analysis.create_index("analyzed_by")
    await mongodb_db.dpr_analysis.create_index("overall_score")
    
    # Risk assessment collection indexes
    await mongodb_db.risk_assessments.create_index("document_id")
    await mongodb_db.risk_assessments.create_index("overall_risk_score")

async def close_db():
    """Close database connections"""
    global mongodb_client, redis_client
    
    if mongodb_client:
        mongodb_client.close()
        print("👋 MongoDB connection closed")
    
    if redis_client:
        try:
            await redis_client.close()
            print("👋 Redis connection closed")
        except Exception:
            pass

def get_mongodb() -> AsyncIOMotorDatabase:
    """Get MongoDB database instance"""
    return mongodb_db

def get_gridfs() -> AsyncIOMotorGridFSBucket:
    """Get GridFS instance for file storage"""
    return mongodb_gridfs

def get_redis() -> Any:
    """Get Redis client instance"""
    return redis_client