"""
DPR Dependencies: FastAPI dependencies for DPR-related endpoints
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from typing import Optional, Dict, Any
from bson import ObjectId

from app.services.dpr_database_service import dpr_db_service
from app.services.dpr_parser import EnhancedDPRParser
from app.services.dpr_file_service import dpr_file_service
from app.ml.inference.enhanced_risk_model import EnhancedRiskModel

# Initialize parsers and models
dpr_parser = EnhancedDPRParser()
risk_model = EnhancedRiskModel()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

async def get_current_user(token: str = Depends(oauth2_scheme)):
    """
    Get the current authenticated user from the token
    This is a placeholder - implement your actual authentication logic here
    """
    # TODO: Implement actual token validation
    return {"user_id": "test_user", "email": "test@example.com"}

async def process_dpr_document(file_path: str, user_id: str) -> Dict[str, Any]:
    """
    Process a DPR document and return analysis results
    
    Args:
        file_path: Path to the uploaded DPR document
        user_id: ID of the user who uploaded the document
        
    Returns:
        Dict containing analysis results
    """
    try:
        # Extract text from the document
        text_content = await dpr_file_service.extract_text_from_file(file_path)
        
        # Parse the DPR document
        parsed_data = dpr_parser.parse_text(text_content)
        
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
        }
        
        return analysis_result
        
    except Exception as e:
        # Log the error and re-raise
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing DPR document: {str(e)}"
        )

async def get_document_or_404(document_id: str) -> Dict[str, Any]:
    """
    Get a DPR document by ID or raise 404 if not found
    """
    document = await dpr_db_service.get_dpr_document(document_id)
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {document_id} not found"
        )
    return document

async def validate_document_access(
    document_id: str, 
    current_user: Dict[str, Any] = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Validate that the current user has access to the specified document
    """
    document = await get_document_or_404(document_id)
    
    # In a real app, you would check if the user has permission to access this document
    # For now, we'll just return the document if it exists
    return document
