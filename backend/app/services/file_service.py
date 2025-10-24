"""
FileService: utilities for handling uploaded files safely.
"""
import os
import uuid
from datetime import datetime
from typing import Optional

from fastapi import UploadFile
import aiofiles

from app.core.config import settings


class FileService:
    def __init__(self, base_dir: Optional[str] = None) -> None:
        self.base_dir = base_dir or settings.UPLOAD_FOLDER

    def _ensure_dir(self, path: str) -> None:
        os.makedirs(path, exist_ok=True)

    def get_user_upload_dir(self, user_id: Optional[str] = None) -> str:
        today = datetime.utcnow()
        user_segment = str(user_id) if user_id else "anonymous"
        path = os.path.join(
            self.base_dir,
            user_segment,
            f"{today.year:04d}",
            f"{today.month:02d}",
            f"{today.day:02d}",
        )
        self._ensure_dir(path)
        return path

    def _unique_filename(self, original_name: str) -> str:
        name, ext = os.path.splitext(original_name)
        return f"{name}_{uuid.uuid4().hex}{ext}"

    def is_allowed_extension(self, filename: str) -> bool:
        """
        Check if the file extension is allowed based on settings.
        
        Args:
            filename: The filename to check
            
        Returns:
            bool: True if extension is allowed, False otherwise
        """
        if not filename:
            return False
        
        _, ext = os.path.splitext(filename.lower())
        if not ext:  # No extension
            return False
            
        return ext in set(settings.ALLOWED_EXTENSIONS)

    def is_allowed_size(self, size_bytes: int) -> bool:
        """
        Check if file size is within configured maximum and not empty.
        
        Args:
            size_bytes: File size in bytes
            
        Returns:
            bool: True if size is allowed, False otherwise
        """
        # Files must have some content (at least 1 byte)
        if size_bytes <= 0:
            return False
            
        # Must not exceed max size limit
        return size_bytes <= int(settings.MAX_FILE_SIZE)
        
    def validate_file(self, filename: str, size_bytes: int) -> tuple[bool, Optional[str]]:
        """
        Validate both file extension and size in a single call.
        
        Args:
            filename: The filename to check
            size_bytes: File size in bytes
            
        Returns:
            tuple: (is_valid, error_message)
        """
        if not self.is_allowed_extension(filename):
            return False, f"File type not allowed. Supported types: {settings.ALLOWED_EXTENSIONS}"
            
        if not self.is_allowed_size(size_bytes):
            max_size_mb = settings.MAX_FILE_SIZE / (1024 * 1024)
            return False, f"File too large. Maximum size: {max_size_mb:.2f}MB"
            
        return True, None

    async def save_uploaded_file(self, upload_file: UploadFile, user_id: Optional[str] = None) -> str:
        """
        Persist an UploadFile to disk using async streaming.

        Returns: absolute file path saved.
        """
        target_dir = self.get_user_upload_dir(user_id)
        safe_name = self._unique_filename(upload_file.filename or "upload.bin")
        abs_path = os.path.join(target_dir, safe_name)

        # Stream write in chunks
        chunk_size = 1024 * 1024  # 1 MB
        async with aiofiles.open(abs_path, "wb") as out:
            while True:
                chunk = await upload_file.read(chunk_size)
                if not chunk:
                    break
                await out.write(chunk)

        # Reset pointer so caller can re-read if needed
        await upload_file.seek(0)

        return abs_path
        
    async def delete_file(self, file_path: str) -> bool:
        """
        Delete a file from storage.
        
        Args:
            file_path: Absolute path to the file to delete
            
        Returns:
            bool: True if file was deleted, False otherwise
            
        Raises:
            FileNotFoundError: If file doesn't exist
            PermissionError: If file cannot be deleted due to permissions
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
            
        try:
            os.remove(file_path)
            return True
        except Exception as e:
            raise e
            