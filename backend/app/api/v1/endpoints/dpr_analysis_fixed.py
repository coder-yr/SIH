"""
Fix for dpr_analysis.py
"""
from fastapi import APIRouter
from typing import Dict, Any

# Create the router
router = APIRouter()

# Define the endpoint without dependencies
@router.get("/status/{document_id}", response_model=Dict[str, Any])
async def analysis_status(document_id: str) -> Dict[str, Any]:
    """
    Get analysis status and results for a document.
    """
    # Just return a dummy response to test routing
    return {
        "document_id": document_id,
        "status": "test_response",
        "message": "This is a test endpoint to verify routing"
    }