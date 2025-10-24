"""
Dependencies for FastAPI endpoints
"""
from fastapi import Depends
from app.core.database import get_mongodb
from app.services.analysis_service import AnalysisService
from motor.motor_asyncio import AsyncIOMotorDatabase

async def get_analysis_service(db: AsyncIOMotorDatabase = Depends(get_mongodb)) -> AnalysisService:
    """
    Dependency provider for AnalysisService
    """
    return AnalysisService(db)