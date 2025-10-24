"""
MongoDB database service for DPR Assessment System
"""
import os
from typing import Optional, List, Dict, Any
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase, AsyncIOMotorGridFSBucket
from gridfs import NoFile
import gridfs
from bson import ObjectId
from datetime import datetime

from app.core.config import settings

class MongoDB:
    client: Optional[AsyncIOMotorClient] = None
    database: Optional[AsyncIOMotorDatabase] = None
    gridfs: Optional[AsyncIOMotorGridFSBucket] = None

# Global MongoDB instance
mongodb = MongoDB()

async def connect_to_mongo():
    """Create database connection"""
    mongodb.client = AsyncIOMotorClient(settings.MONGODB_URL)
    mongodb.database = mongodb.client[settings.MONGODB_DB]
    mongodb.gridfs = AsyncIOMotorGridFSBucket(mongodb.database)
    
    # Test connection
    await mongodb.client.admin.command('ping')
    print("✅ Connected to MongoDB successfully")

async def close_mongo_connection():
    """Close database connection"""
    if mongodb.client:
        mongodb.client.close()
        print("👋 Disconnected from MongoDB")

def get_database() -> AsyncIOMotorDatabase:
    """Get MongoDB database instance"""
    return mongodb.database

def get_gridfs() -> AsyncIOMotorGridFSBucket:
    """Get GridFS instance for file storage"""
    return mongodb.gridfs

# Collection names
class Collections:
    USERS = "users"
    DPR_DOCUMENTS = "dpr_documents"
    DPR_ANALYSIS = "dpr_analysis"
    RISK_ASSESSMENTS = "risk_assessments"
    COMPLIANCE_CHECKS = "compliance_checks"
    AUDIT_LOGS = "audit_logs"

# Database service classes
class UserService:
    def __init__(self, database: AsyncIOMotorDatabase):
        self.collection = database[Collections.USERS]

    async def create_user(self, user_data: Dict[str, Any]) -> str:
        """Create a new user"""
        user_data["created_at"] = datetime.utcnow()
        result = await self.collection.insert_one(user_data)
        return str(result.inserted_id)

    async def get_user_by_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user by ID"""
        user = await self.collection.find_one({"_id": ObjectId(user_id)})
        return user

    async def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get user by email"""
        user = await self.collection.find_one({"email": email})
        return user

    async def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """Get user by username"""
        user = await self.collection.find_one({"username": username})
        return user

    async def update_user(self, user_id: str, update_data: Dict[str, Any]) -> bool:
        """Update user"""
        update_data["updated_at"] = datetime.utcnow()
        result = await self.collection.update_one(
            {"_id": ObjectId(user_id)}, 
            {"$set": update_data}
        )
        return result.modified_count > 0

    async def update_last_login(self, user_id: str):
        """Update user's last login time"""
        await self.collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {"last_login": datetime.utcnow()}}
        )

class DPRDocumentService:
    def __init__(self, database: AsyncIOMotorDatabase):
        self.collection = database[Collections.DPR_DOCUMENTS]

    async def create_document(self, doc_data: Dict[str, Any]) -> str:
        """Create a new DPR document"""
        doc_data["created_at"] = datetime.utcnow()
        doc_data["updated_at"] = datetime.utcnow()
        result = await self.collection.insert_one(doc_data)
        return str(result.inserted_id)

    async def get_document_by_id(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """Get document by ID"""
        doc = await self.collection.find_one({"_id": ObjectId(doc_id)})
        return doc

    async def get_documents_by_user(self, user_id: str, skip: int = 0, limit: int = 50) -> List[Dict[str, Any]]:
        """Get documents uploaded by a user"""
        cursor = self.collection.find({"uploaded_by": ObjectId(user_id)}).skip(skip).limit(limit)
        documents = await cursor.to_list(length=limit)
        return documents

    async def get_all_documents(self, skip: int = 0, limit: int = 50) -> List[Dict[str, Any]]:
        """Get all documents with pagination"""
        cursor = self.collection.find().skip(skip).limit(limit).sort("created_at", -1)
        documents = await cursor.to_list(length=limit)
        return documents

    async def update_document_status(self, doc_id: str, status: str) -> bool:
        """Update document status"""
        result = await self.collection.update_one(
            {"_id": ObjectId(doc_id)},
            {"$set": {"status": status, "updated_at": datetime.utcnow()}}
        )
        return result.modified_count > 0

    async def update_extracted_text(self, doc_id: str, extracted_text: str) -> bool:
        """Update document with extracted text"""
        result = await self.collection.update_one(
            {"_id": ObjectId(doc_id)},
            {
                "$set": {
                    "extracted_text": extracted_text,
                    "text_extraction_status": "completed",
                    "updated_at": datetime.utcnow()
                }
            }
        )
        return result.modified_count > 0

    async def get_documents_by_status(self, status: str) -> List[Dict[str, Any]]:
        """Get documents by status"""
        cursor = self.collection.find({"status": status})
        documents = await cursor.to_list(length=None)
        return documents

    async def get_document_stats(self) -> Dict[str, int]:
        """Get document statistics"""
        total = await self.collection.count_documents({})
        uploaded = await self.collection.count_documents({"status": "uploaded"})
        processing = await self.collection.count_documents({"status": "processing"})
        analyzed = await self.collection.count_documents({"status": "analyzed"})
        
        return {
            "total": total,
            "uploaded": uploaded,
            "processing": processing,
            "analyzed": analyzed
        }

class DPRAnalysisService:
    def __init__(self, database: AsyncIOMotorDatabase):
        self.collection = database[Collections.DPR_ANALYSIS]

    async def create_analysis(self, analysis_data: Dict[str, Any]) -> str:
        """Create analysis result"""
        analysis_data["created_at"] = datetime.utcnow()
        analysis_data["updated_at"] = datetime.utcnow()
        result = await self.collection.insert_one(analysis_data)
        return str(result.inserted_id)

    async def get_analysis_by_document_id(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """Get analysis by document ID"""
        analysis = await self.collection.find_one({"document_id": ObjectId(doc_id)})
        return analysis

    async def get_analysis_by_id(self, analysis_id: str) -> Optional[Dict[str, Any]]:
        """Get analysis by ID"""
        analysis = await self.collection.find_one({"_id": ObjectId(analysis_id)})
        return analysis

    async def update_analysis(self, analysis_id: str, update_data: Dict[str, Any]) -> bool:
        """Update analysis"""
        update_data["updated_at"] = datetime.utcnow()
        result = await self.collection.update_one(
            {"_id": ObjectId(analysis_id)},
            {"$set": update_data}
        )
        return result.modified_count > 0

class RiskAssessmentService:
    def __init__(self, database: AsyncIOMotorDatabase):
        self.collection = database[Collections.RISK_ASSESSMENTS]

    async def create_risk_assessment(self, risk_data: Dict[str, Any]) -> str:
        """Create risk assessment"""
        risk_data["created_at"] = datetime.utcnow()
        risk_data["updated_at"] = datetime.utcnow()
        result = await self.collection.insert_one(risk_data)
        return str(result.inserted_id)

    async def get_risk_assessment_by_document_id(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """Get risk assessment by document ID"""
        risk = await self.collection.find_one({"document_id": ObjectId(doc_id)})
        return risk

class FileService:
    def __init__(self, gridfs: AsyncIOMotorGridFSBucket):
        self.gridfs = gridfs

    async def store_file(self, file_data: bytes, filename: str, metadata: Dict[str, Any] = None) -> ObjectId:
        """Store file in GridFS"""
        file_id = await self.gridfs.upload_from_stream(
            filename,
            file_data,
            metadata=metadata
        )
        return file_id

    async def get_file(self, file_id: ObjectId) -> bytes:
        """Retrieve file from GridFS"""
        grid_out = await self.gridfs.open_download_stream(file_id)
        contents = await grid_out.read()
        return contents

    async def delete_file(self, file_id: ObjectId) -> bool:
        """Delete file from GridFS"""
        try:
            await self.gridfs.delete(file_id)
            return True
        except Exception:
            return False

# Service factory functions
def get_user_service() -> UserService:
    """Get user service instance"""
    return UserService(get_database())

def get_document_service() -> DPRDocumentService:
    """Get document service instance"""
    return DPRDocumentService(get_database())

def get_analysis_service() -> DPRAnalysisService:
    """Get analysis service instance"""
    return DPRAnalysisService(get_database())

def get_risk_service() -> RiskAssessmentService:
    """Get risk assessment service instance"""
    return RiskAssessmentService(get_database())

def get_file_service() -> FileService:
    """Get file service instance"""
    return FileService(get_gridfs())