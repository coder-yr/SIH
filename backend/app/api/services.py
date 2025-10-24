"""
Dependency injection for services.
Provides ready-to-use service instances and allows for easy testing with mock services.
"""
from typing import Optional
from functools import lru_cache

from fastapi import Depends

from app.core.config import settings
from app.services.file_service import FileService
from app.services.pdf_service import PDFService


@lru_cache()
def get_settings():
    """Returns the global settings object, cached for performance"""
    return settings


def get_file_service(base_dir: Optional[str] = None) -> FileService:
    """
    Returns a FileService instance.
    
    Args:
        base_dir: Optional override for the base directory
        
    Returns:
        FileService: A configured file service instance
    """
    return FileService(base_dir=base_dir or settings.UPLOAD_FOLDER)


def get_pdf_service() -> PDFService:
    """
    Returns a PDFService instance.
    
    Returns:
        PDFService: A PDF service instance
    """
    return PDFService()