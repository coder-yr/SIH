"""
DPR File Service: Handles file operations specific to DPR documents
"""
import os
import shutil
import uuid
from pathlib import Path
from typing import Optional, Tuple, BinaryIO, Union, List
from datetime import datetime

from fastapi import UploadFile, HTTPException
import aiofiles
from fastapi.responses import FileResponse

from app.core.config import settings


class DPRFileService:
    """Handles file operations for DPR documents"""
    
    def __init__(self, base_dir: Optional[str] = None) -> None:
        self.base_dir = Path(base_dir or settings.UPLOAD_FOLDER) / 'dpr_documents'
        self.allowed_extensions = {
            '.pdf', '.doc', '.docx', '.txt',
            '.xls', '.xlsx', '.ppt', '.pptx'
        }
        self.max_file_size = 50 * 1024 * 1024  # 50MB

    def _ensure_dir(self, path: Union[str, Path]) -> None:
        """Ensure directory exists"""
        path = Path(path)
        path.mkdir(parents=True, exist_ok=True)

    def get_upload_dir(self, subfolder: str = '') -> Path:
        """Get upload directory path with optional subfolder"""
        today = datetime.utcnow()
        path = self.base_dir / subfolder / f"{today.year:04d}" / f"{today.month:02d}" / f"{today.day:02d}"
        self._ensure_dir(path)
        return path

    def get_unique_filename(self, original_name: str) -> Tuple[Path, str]:
        """Generate a unique filename while preserving extension"""
        ext = Path(original_name).suffix.lower()
        if not ext or ext not in self.allowed_extensions:
            raise ValueError(f"Unsupported file type: {ext}")
            
        unique_id = uuid.uuid4().hex
        filename = f"dpr_{unique_id}{ext}"
        return self.get_upload_dir() / filename, filename

    def is_allowed_file(self, filename: str) -> bool:
        """Check if file has an allowed extension"""
        if not filename:
            return False
        return Path(filename).suffix.lower() in self.allowed_extensions

    async def save_upload_file(self, upload_file: UploadFile, subfolder: str = '') -> str:
        """Save uploaded file with size validation"""
        if not self.is_allowed_file(upload_file.filename):
            raise ValueError(f"File type not allowed: {upload_file.filename}")

        # Get file size by reading the content
        content = await upload_file.read()
        if len(content) > self.max_file_size:
            raise ValueError(f"File size exceeds {self.max_file_size/1024/1024}MB limit")

        # Reset file pointer
        await upload_file.seek(0)
        
        # Generate unique filename and save
        file_path, _ = self.get_unique_filename(upload_file.filename)
        
        async with aiofiles.open(file_path, 'wb') as buffer:
            await buffer.write(content)
        
        return str(file_path)

    def get_file_path(self, filename: str, subfolder: str = '') -> Optional[Path]:
        """Get full path to a file if it exists"""
        file_path = self.base_dir / subfolder / filename
        return file_path if file_path.exists() else None

    async def delete_file(self, filepath: Union[str, Path]) -> bool:
        """Delete a file if it exists"""
        file_path = Path(filepath) if isinstance(filepath, str) else filepath
        try:
            if file_path.exists():
                if file_path.is_file():
                    file_path.unlink()
                else:
                    shutil.rmtree(file_path)
                return True
            return False
        except Exception as e:
            raise IOError(f"Error deleting file {file_path}: {str(e)}")

    async def serve_file(self, filepath: Union[str, Path], filename: str = None) -> FileResponse:
        """Serve a file for download"""
        file_path = Path(filepath) if isinstance(filepath, str) else filepath
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        return FileResponse(
            file_path,
            filename=filename or file_path.name,
            media_type=self.get_mime_type(file_path.name)
        )

    def get_mime_type(self, filename: str) -> str:
        """Get MIME type based on file extension"""
        ext = Path(filename).suffix.lower()
        return {
            '.pdf': 'application/pdf',
            '.doc': 'application/msword',
            '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            '.xls': 'application/vnd.ms-excel',
            '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            '.ppt': 'application/vnd.ms-powerpoint',
            '.pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
            '.txt': 'text/plain',
        }.get(ext, 'application/octet-stream')

    async def extract_text_from_file(self, filepath: Union[str, Path]) -> str:
        """Extract text content from supported document types"""
        file_path = Path(filepath) if isinstance(filepath, str) else filepath
        ext = file_path.suffix.lower()
        
        try:
            if ext == '.pdf':
                return await self._extract_text_from_pdf(file_path)
            elif ext in ('.doc', '.docx'):
                return await self._extract_text_from_docx(file_path)
            elif ext in ('.xls', '.xlsx'):
                return await self._extract_text_from_excel(file_path)
            elif ext in ('.txt', '.md'):
                async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
                    return await f.read()
            else:
                raise ValueError(f"Unsupported file type for text extraction: {ext}")
        except Exception as e:
            raise IOError(f"Error extracting text from {file_path}: {str(e)}")

    async def _extract_text_from_pdf(self, filepath: Path) -> str:
        """Extract text from PDF file"""
        try:
            import PyPDF2
            text = []
            async with aiofiles.open(filepath, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(await f.read())
                for page in pdf_reader.pages:
                    text.append(page.extract_text() or '')
            return '\n'.join(text)
        except ImportError:
            raise ImportError("PyPDF2 is required for PDF text extraction. Install with: pip install pypdf2")

    async def _extract_text_from_docx(self, filepath: Path) -> str:
        """Extract text from DOCX file"""
        try:
            import docx2txt
            return docx2txt.process(filepath)
        except ImportError:
            raise ImportError("python-docx is required for DOCX text extraction. Install with: pip install python-docx")

    async def _extract_text_from_excel(self, filepath: Path) -> str:
        """Extract text from Excel file"""
        try:
            import pandas as pd
            df = pd.read_excel(filepath, sheet_name=None)
            text_parts = []
            for sheet_name, sheet_data in df.items():
                text_parts.append(f"--- Sheet: {sheet_name} ---")
                text_parts.append(sheet_data.to_string())
            return '\n'.join(text_parts)
        except ImportError:
            raise ImportError("pandas and openpyxl are required for Excel text extraction. Install with: pip install pandas openpyxl")


# Global instance for easy import
dpr_file_service = DPRFileService()
