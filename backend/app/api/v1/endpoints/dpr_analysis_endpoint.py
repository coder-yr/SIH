"""
DPR Analysis API Endpoint
Handles document upload, analysis, and result retrieval
"""
import os
import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks, Depends
from fastapi.responses import JSONResponse, FileResponse
from typing import Dict, Any, List, Optional
from pydantic import BaseModel
import logging
from datetime import datetime

from ....services.dpr_parser import EnhancedDPRParser, DPRExtractedData
from ....ml.inference.enhanced_risk_model import EnhancedRiskModel
from ....services.file_service import save_upload_file
from ....db.mongodb import get_database
from ....core.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize models
parser = EnhancedDPRParser()
risk_model = EnhancedRiskModel()

class DPRUploadResponse(BaseModel):
    document_id: str
    status: str
    message: Optional[str] = None

class RiskScore(BaseModel):
    category: str
    score: float
    trend: Optional[str] = None

class RiskFactor(BaseModel):
    description: str
    severity: str
    mitigation: str

class AnalysisResult(BaseModel):
    document_id: str
    status: str
    analysis: Dict[str, Any]

async def process_dpr_file(file_path: str, document_id: str):
    """Background task to process DPR file and store results"""
    db = await get_database()
    collection = db[settings.MONGO_COLLECTION_DPR]
    
    try:
        # Update status to processing
        await collection.update_one(
            {"_id": document_id},
            {"$set": {"status": "processing"}}
        )
        
        # Read and parse the document
        with open(file_path, 'r', encoding='utf-8') as f:
            text_content = f.read()
        
        # Parse DPR document
        parsed_data = parser.parse_text(text_content)
        
        # Predict risks
        risk_predictions = risk_model.predict_risks(parsed_data.__dict__)
        
        # Generate recommendations
        recommendations = risk_model.generate_mitigation_recommendations(
            parsed_data.__dict__, 
            risk_predictions
        )
        
        # Prepare analysis result
        analysis_result = {
            "project_info": {
                "title": parsed_data.project_title,
                "type": parsed_data.project_type,
                "location": parsed_data.location,
                "total_cost": parsed_data.total_cost,
                "duration_months": parsed_data.duration_months,
            },
            "risk_scores": [
                {"category": k, "score": v, "trend": "stable"}
                for k, v in risk_predictions.items()
                if k != 'overall_risk'
            ],
            "risk_factors": parsed_data.risk_factors,
            "recommendations": recommendations,
            "overall_risk": risk_predictions.get('overall_risk', 0.0),
            "analyzed_at": datetime.utcnow().isoformat(),
        }
        
        # Save results to database
        await collection.update_one(
            {"_id": document_id},
            {
                "$set": {
                    "status": "completed",
                    "analysis_result": analysis_result,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
    except Exception as e:
        logger.error(f"Error processing DPR: {str(e)}", exc_info=True)
        await collection.update_one(
            {"_id": document_id},
            {
                "$set": {
                    "status": "error",
                    "error": str(e),
                    "updated_at": datetime.utcnow()
                }
            }
        )
    finally:
        # Clean up the temporary file
        try:
            os.remove(file_path)
        except Exception as e:
            logger.warning(f"Error removing temporary file: {str(e)}")

@router.post("/upload", response_model=DPRUploadResponse)
async def upload_dpr(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    """Upload and process a DPR document"""
    try:
        # Generate a unique document ID
        document_id = str(uuid.uuid4())
        
        # Save the uploaded file
        file_path = await save_upload_file(file, "dpr_uploads")
        
        # Create initial document in database
        db = await get_database()
        collection = db[settings.MONGO_COLLECTION_DPR]
        
        document = {
            "_id": document_id,
            "original_filename": file.filename,
            "file_path": file_path,
            "status": "uploaded",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        await collection.insert_one(document)
        
        # Start background processing
        background_tasks.add_task(process_dpr_file, file_path, document_id)
        
        return {
            "document_id": document_id,
            "status": "processing",
            "message": "DPR document uploaded and processing started"
        }
        
    except Exception as e:
        logger.error(f"Error uploading DPR: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status/{document_id}")
async def get_dpr_status(document_id: str):
    """Get the status of a DPR analysis"""
    try:
        db = await get_database()
        document = await db[settings.MONGO_COLLECTION_DPR].find_one(
            {"_id": document_id},
            {"status": 1, "error": 1, "analysis_result": 1}
        )
        
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
            
        return {
            "document_id": document_id,
            "status": document.get("status", "unknown"),
            "error": document.get("error"),
            "has_analysis": "analysis_result" in document
        }
        
    except Exception as e:
        logger.error(f"Error getting DPR status: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analyze/{document_id}", response_model=AnalysisResult)
async def get_dpr_analysis(document_id: str):
    """Get the analysis results for a DPR"""
    try:
        db = await get_database()
        document = await db[settings.MONGO_COLLECTION_DPR].find_one(
            {"_id": document_id}
        )
        
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
            
        if document.get("status") != "completed":
            raise HTTPException(
                status_code=400, 
                detail=f"Analysis not complete. Status: {document.get('status')}"
            )
            
        return {
            "document_id": document_id,
            "status": "completed",
            "analysis": document["analysis_result"]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting DPR analysis: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/documents")
async def list_documents(
    status: Optional[str] = None,
    limit: int = 10,
    skip: int = 0
):
    """List all DPR documents with optional filtering"""
    try:
        db = await get_database()
        query = {}
        
        if status:
            query["status"] = status
            
        cursor = db[settings.MONGO_COLLECTION_DPR].find(
            query,
            {
                "_id": 1,
                "original_filename": 1,
                "status": 1,
                "created_at": 1,
                "analysis_result.overall_risk": 1
            }
        ).sort("created_at", -1).skip(skip).limit(limit)
        
        documents = []
        async for doc in cursor:
            documents.append({
                "id": doc["_id"],
                "title": doc.get("original_filename", "Untitled"),
                "status": doc.get("status", "unknown"),
                "upload_date": doc.get("created_at", datetime.utcnow()).isoformat(),
                "overall_risk": doc.get("analysis_result", {}).get("overall_risk")
            })
            
        return {"documents": documents}
        
    except Exception as e:
        logger.error(f"Error listing DPR documents: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

# Add router to FastAPI app in main.py
# from .api.v1.endpoints import dpr_analysis_endpoint
# app.include_router(dpr_analysis_endpoint.router, prefix="/api/dpr", tags=["dpr"])
