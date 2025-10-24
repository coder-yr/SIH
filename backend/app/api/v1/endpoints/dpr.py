"""
DPR API Endpoints
"""
import os
import uuid
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse

from app.services.dpr_database_service import dpr_db_service
from app.services.dpr_file_service import dpr_file_service
from app.api.v1.dependencies.dpr_deps import (
    get_current_user,
    process_dpr_document,
    get_document_or_404,
    validate_document_access
)

router = APIRouter()

@router.post("/upload", status_code=status.HTTP_202_ACCEPTED)
async def upload_dpr_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Upload a DPR document for analysis
    """
    try:
        # Save the uploaded file
        file_path = await dpr_file_service.save_upload_file(file, "dpr_uploads")
        
        # Create document in database
        document_id = str(uuid.uuid4())
        document = {
            "_id": document_id,
            "original_filename": file.filename,
            "file_path": file_path,
            "user_id": current_user["user_id"],
            "status": "uploaded",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        await dpr_db_service.get_collection().insert_one(document)
        
        # Start background processing
        background_tasks.add_task(
            process_and_analyze_document,
            document_id=document_id,
            file_path=file_path,
            user_id=current_user["user_id"]
        )
        
        return {
            "status": "processing",
            "message": "DPR document uploaded and is being processed",
            "document_id": document_id
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

async def process_and_analyze_document(document_id: str, file_path: str, user_id: str):
    """Background task to process and analyze a DPR document"""
    try:
        # Update status to processing
        await dpr_db_service.update_document_status(
            document_id=document_id,
            status="processing"
        )
        
        # Process the document
        analysis_result = await process_dpr_document(file_path, user_id)
        
        # Save analysis results
        await dpr_db_service.update_dpr_document(
            document_id=document_id,
            update_data={
                "status": "completed",
                "analysis_result": analysis_result,
                "analyzed_at": datetime.utcnow()
            }
        )
        
    except Exception as e:
        # Update status to error
        await dpr_db_service.update_document_status(
            document_id=document_id,
            status="error",
            error=str(e)
        )
        
        # Log the error
        print(f"Error processing document {document_id}: {str(e)}")

@router.get("/{document_id}")
async def get_dpr_document(
    document: dict = Depends(validate_document_access)
):
    """
    Get a DPR document by ID
    """
    return document

@router.get("/{document_id}/analysis")
async def get_dpr_analysis(
    document: dict = Depends(validate_document_access)
):
    """
    Get analysis results for a DPR document
    """
    if "analysis_result" not in document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not available for this document"
        )
        
    return document["analysis_result"]

@router.get("/{document_id}/status")
async def get_document_status(
    document_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get the status of a DPR document
    """
    document = await dpr_db_service.get_dpr_document(document_id)
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
        
    return {
        "document_id": document_id,
        "status": document.get("status", "unknown"),
        "error": document.get("error"),
        "has_analysis": "analysis_result" in document
    }

@router.get("/")
async def list_dpr_documents(
    status: Optional[str] = None,
    limit: int = 10,
    skip: int = 0,
    current_user: dict = Depends(get_current_user)
):
    """
    List DPR documents with optional filtering
    """
    # In a real app, you would filter by the current user's documents
    query = {"user_id": current_user["user_id"]}
    if status:
        query["status"] = status
        
    documents = await dpr_db_service.list_dpr_documents(
        status=status,
        user_id=current_user["user_id"],
        limit=limit,
        skip=skip
    )
    
    return {
        "documents": documents,
        "total": len(documents),
        "limit": limit,
        "skip": skip
    }

@router.post("/{document_id}/comments")
async def add_comment(
    document_id: str,
    text: str,
    tags: Optional[List[str]] = None,
    current_user: dict = Depends(get_current_user)
):
    """
    Add a comment to a DPR document
    """
    document = await validate_document_access(document_id, current_user)
    
    updated_doc = await dpr_db_service.add_comment(
        document_id=document_id,
        user_id=current_user["user_id"],
        text=text,
        tags=tags
    )
    
    if not updated_doc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to add comment"
        )
        
    return {"status": "success", "message": "Comment added successfully"}

@router.get("/{document_id}/download")
async def download_document(
    document_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Download the original DPR document
    """
    document = await validate_document_access(document_id, current_user)
    
    file_path = document.get("file_path")
    if not file_path or not os.path.exists(file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document file not found"
        )
        
    return FileResponse(
        file_path,
        filename=document.get("original_filename", "document.pdf"),
        media_type="application/octet-stream"
    )

# Add error handlers
@router.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

@router.exception_handler(Exception)
async def generic_exception_handler(request, exc):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unexpected error occurred"}
    )
