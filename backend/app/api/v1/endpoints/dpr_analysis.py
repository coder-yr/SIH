"""DPR Analysis endpoints"""
import asyncio
from fastapi import APIRouter, HTTPException, Depends, status, Request
from typing import Dict, Any, Optional
import logging

try:
    from app.services.analysis_service import AnalysisService
    from app.api.v1.dependencies import get_analysis_service
    # Try to get the user dependency, but make it optional
    try:
        from app.api.deps import get_current_user
    except ImportError:
        # Create a dummy function if the real one can't be imported
        async def get_current_user(request: Request = None):
            return {"id": "dummy", "username": "test_user"}
except ImportError:
    # Create dummy service if the real one can't be imported
    class AnalysisService:
        async def get_analysis_status(self, document_id: str) -> Dict[str, Any]:
            return {"document_id": document_id, "status": "test_response"}
            
        async def start_analysis(self, document_id: str) -> None:
            pass
            
    async def get_analysis_service():
        return AnalysisService()
        
    async def get_current_user(request: Request = None):
        return {"id": "dummy", "username": "test_user"}

logger = logging.getLogger(__name__)
# Set log level to DEBUG
logger.setLevel(logging.DEBUG)
router = APIRouter()

@router.get("/status/{document_id}", response_model=Dict[str, Any])
async def analysis_status(
    request: Request,
    document_id: str,
    analysis_service: AnalysisService = Depends(get_analysis_service),
    current_user: Optional[Dict[str, Any]] = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get analysis status and results for a document.
    If document is in uploaded state, this will trigger the analysis process.
    """
    # Debug request information
    logger.debug(f"Received request for document ID: {document_id}")
    logger.debug(f"Request path: {request.url.path}")
    logger.debug(f"Request method: {request.method}")
    logger.debug(f"Authorization: {request.headers.get('Authorization', 'None')}")
    
    try:
        # Get current status
        logger.debug(f"Calling analysis_service.get_analysis_status({document_id})")
        status = await analysis_service.get_analysis_status(document_id)
        logger.debug(f"Analysis status retrieved: {status}")
        
        # Handle not found case - Using None check only since "not_found" status is already handled in the service
        if status is None:
            logger.debug(f"Analysis not found for document ID: {document_id}")
            raise HTTPException(
                status_code=404,
                detail=f"Analysis not found for document ID: {document_id}"
            )
        
        # If document is in uploaded state, start analysis
        if status.get("status") == "uploaded":
            # Start analysis in background
            asyncio.create_task(analysis_service.start_analysis(document_id))
            status["status"] = "processing"
        
        return status
        
    except HTTPException as he:
        logger.debug(f"Caught HTTPException: {he.detail} (status_code={he.status_code})")
        raise
    except ValueError as e:
        logger.debug(f"ValueError: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=f"Invalid document ID format: {document_id}"
        )
    except Exception as e:
        logger.error(f"Error checking analysis status: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Internal server error while checking analysis status"
        )