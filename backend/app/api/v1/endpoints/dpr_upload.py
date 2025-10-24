"""
DPR upload endpoint (MongoDB-backed)

This module provides a minimal, working /dpr/upload route that:
- Authenticates via Bearer JWT
- Saves the uploaded file using FileService
- Persists metadata in MongoDB and returns a document_id

Note: Other document listing/detail/delete endpoints were SQLAlchemy-based and
are intentionally omitted here to avoid import/runtime errors during the Mongo migration.
"""
import os
import logging
from typing import Optional
from fastapi import APIRouter, File, UploadFile, HTTPException, Depends
from fastapi.responses import JSONResponse

from motor.motor_asyncio import AsyncIOMotorClient
from jose import jwt, JWTError
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from bson import ObjectId

from app.core.config import settings
from app.services.file_service import FileService
from app.services.pdf_service import PDFService
from app.services.nlp_service import NLPService
from app.api.services import get_file_service, get_pdf_service

router = APIRouter()
logger = logging.getLogger(__name__)
security = HTTPBearer()

# MongoDB connection (reuse same settings as auth)
_client = AsyncIOMotorClient(settings.MONGODB_URL)
_db = _client[settings.MONGODB_DB]
_users = _db["users"]
_documents = _db["documents"]

@router.post("/upload", response_model=dict)
async def upload_dpr(
    file: UploadFile = File(...),
    title: Optional[str] = None,
    description: Optional[str] = None,
    project_type: Optional[str] = None,
    state: Optional[str] = None,
    district: Optional[str] = None,
    estimated_cost: Optional[float] = None,
    project_duration: Optional[int] = None,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    file_service: FileService = Depends(get_file_service),
    pdf_service: PDFService = Depends(get_pdf_service),
):
    """
    Upload a new DPR document for analysis
    
    Args:
        file: PDF/DOC file containing the DPR
        title: Project title
        description: Project description
        project_type: Type of project (road, healthcare, tourism, etc.)
        state: North Eastern state
        district: District within the state
        estimated_cost: Estimated project cost in INR
        project_duration: Project duration in months
    credentials: Authorization Bearer token (derived automatically)
        
    Returns:
        dict: Upload confirmation with document ID
    """
    
    # Validate file
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    
    # Read content to calculate size
    content = await file.read()
    file_size = len(content)
    await file.seek(0)  # Reset file pointer
    
    # Use combined validation from FileService
    is_valid, error_message = file_service.validate_file(file.filename, file_size)
    if not is_valid:
        status_code = 413 if "large" in error_message else 400
        raise HTTPException(status_code=status_code, detail=error_message)
    
    # Validate token and resolve current user
    try:
        token = credentials.credentials
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username = payload.get("sub")
        if not username:
            raise HTTPException(status_code=401, detail="Could not validate credentials")
        user = await _users.find_one({"username": username})
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        user_id = user.get("_id")
    except JWTError:
        raise HTTPException(status_code=401, detail="Could not validate credentials")

    try:
        # Save file using FileService (handles directory creation, path generation)
        file_path = await file_service.save_uploaded_file(file, user_id=str(user_id))
        logger.info(f"File saved successfully: {os.path.basename(file_path)}")
        
        # Extract full information from PDF using PDFService (text + tables)
        extracted_info = {}
        fname_lower = file.filename.lower()
        if fname_lower.endswith(".pdf"):
            try:
                extracted_info = await pdf_service.extract_full_info(file_path)
            except Exception as e:
                logger.warning(f"Full PDF extraction failed, falling back to basic info: {e}")
                extracted_info = await pdf_service.extract_basic_info(file_path)
        elif fname_lower.endswith(".docx"):
            try:
                text_content = ""
                extraction_method = None
                try:
                    import docx2txt  # type: ignore
                    text_content = docx2txt.process(file_path) or ""
                    extraction_method = "docx2txt"
                except Exception:
                    try:
                        import docx  # type: ignore
                        _d = docx.Document(file_path)
                        text_content = "\n".join([p.text for p in _d.paragraphs if p.text])
                        extraction_method = "python-docx"
                    except Exception as e2:
                        logger.warning(f"DOCX extraction failed: {e2}")
                extracted_info = {
                    "text": text_content,
                    "text_preview": (text_content[:400] if text_content else ""),
                    "page_count": None,
                    "metadata": {},
                    "tables": [],
                    "extraction_method": extraction_method,
                    "table_extraction_method": None,
                    "warnings": [],
                    "errors": []
                }
            except Exception as e:
                logger.error(f"Unhandled DOCX extraction error: {e}")
        elif fname_lower.endswith(".txt"):
            try:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    text_content = f.read()
                extracted_info = {
                    "text": text_content,
                    "text_preview": (text_content[:400] if text_content else ""),
                    "page_count": None,
                    "metadata": {},
                    "tables": [],
                    "extraction_method": "plain-text",
                    "table_extraction_method": None,
                    "warnings": [],
                    "errors": []
                }
            except Exception as e:
                logger.error(f"TXT read failed: {e}")

        # Language detection (best effort)
        language = None
        try:
            if isinstance(extracted_info, dict) and extracted_info.get("text"):
                nlp = NLPService()
                language = nlp.detect_language(extracted_info.get("text", ""))
        except Exception:
            language = None

        # Get file extension for database record
        _, file_extension = os.path.splitext(file.filename.lower())

        # Create MongoDB document record
        doc = {
            "title": title or file.filename,
            "description": description,
            "file_name": file.filename,
            "file_path": file_path,
            "file_size": file_size,
            "file_type": file_extension,
            "project_type": project_type,
            "state": state,
            "district": district,
            "estimated_cost": estimated_cost,
            "project_duration": project_duration,
            "submitted_by_id": user_id,  # ObjectId
            "status": "uploaded",
            "extracted_info": extracted_info,  # Save extracted full info (text, tables, metadata)
            "language": language,
        }

        insert_result = await _documents.insert_one(doc)

        return {
            "message": "DPR uploaded successfully",
            "document_id": str(insert_result.inserted_id),
            "file_name": file.filename,
            "file_size": file_size,
            "extracted_info": extracted_info,
            "status": "uploaded",
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.get("/documents/{document_id}", response_model=dict)
async def get_document(
    document_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Get document details by ID
    
    Args:
        document_id: MongoDB ObjectId of the document
        credentials: Authorization Bearer token
        
    Returns:
        dict: Document details including metadata and file info
    """
    try:
        # Validate token
        token = credentials.credentials
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username = payload.get("sub")
        if not username:
            raise HTTPException(status_code=401, detail="Could not validate credentials")
    except JWTError:
        raise HTTPException(status_code=401, detail="Could not validate credentials")
    
    try:
        # Fetch document from MongoDB
        if not ObjectId.is_valid(document_id):
            raise HTTPException(status_code=400, detail="Invalid document ID format")
        
        document = await _documents.find_one({"_id": ObjectId(document_id)})
        
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Convert ObjectId to string for JSON serialization
        document["_id"] = str(document["_id"])
        if "submitted_by_id" in document:
            document["submitted_by_id"] = str(document["submitted_by_id"])
        
        return {
            "success": True,
            "document": document
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching document: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch document: {str(e)}")


@router.get("/documents", response_model=dict)
async def list_documents(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    skip: int = 0,
    limit: int = 50
):
    """
    List all documents for the authenticated user
    
    Args:
        credentials: Authorization Bearer token
        skip: Number of documents to skip (pagination)
        limit: Maximum number of documents to return
        
    Returns:
        dict: List of documents
    """
    try:
        # Validate token
        token = credentials.credentials
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username = payload.get("sub")
        if not username:
            raise HTTPException(status_code=401, detail="Could not validate credentials")
        
        user = await _users.find_one({"username": username})
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        user_id = user.get("_id")
    except JWTError:
        raise HTTPException(status_code=401, detail="Could not validate credentials")
    
    try:
        # Fetch documents from MongoDB
        cursor = _documents.find({"submitted_by_id": user_id}).skip(skip).limit(limit)
        documents = await cursor.to_list(length=limit)
        
        # Convert ObjectIds to strings
        for doc in documents:
            doc["_id"] = str(doc["_id"])
            if "submitted_by_id" in doc:
                doc["submitted_by_id"] = str(doc["submitted_by_id"])
        
        total = await _documents.count_documents({"submitted_by_id": user_id})
        
        return {
            "success": True,
            "documents": documents,
            "total": total,
            "skip": skip,
            "limit": limit
        }
        
    except Exception as e:
        logger.error(f"Error listing documents: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to list documents: {str(e)}")