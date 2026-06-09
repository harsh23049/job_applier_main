"""
File handling utilities for uploads and processing
"""

import os
import uuid
import shutil
import logging
import aiofiles
from typing import Optional, Tuple, Dict, Any
from fastapi import UploadFile, HTTPException, status
from pathlib import Path

from ..config import get_settings

logger = logging.getLogger(__name__)

settings = get_settings()


class FileHandler:
    """Handle file uploads and processing"""
    
    ALLOWED_EXTENSIONS = {'.pdf', '.docx', '.doc'}
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    
    @staticmethod
    def validate_file(file: UploadFile) -> None:
        """Validate uploaded file"""
        
        # Check if filename is provided and safe
        if not file.filename:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Filename is required"
            )
        
        # Sanitize filename - prevent path traversal
        if ".." in file.filename or "/" in file.filename or "\\" in file.filename:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid filename - path traversal not allowed"
            )
        
        # Check file extension
        file_extension = Path(file.filename).suffix.lower()
        if file_extension not in FileHandler.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File type not allowed. Allowed types: {', '.join(FileHandler.ALLOWED_EXTENSIONS)}"
            )
        
        # Check file size (if available)
        if hasattr(file, 'size') and file.size and file.size > FileHandler.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File too large. Maximum size: {FileHandler.MAX_FILE_SIZE // (1024*1024)}MB"
            )
    
    @staticmethod
    def generate_filename(original_filename: str, user_id: int) -> str:
        """Generate unique filename"""
        file_extension = Path(original_filename).suffix.lower()
        unique_id = str(uuid.uuid4())
        return f"user_{user_id}_{unique_id}{file_extension}"
    
    @staticmethod
    async def save_upload_file(file: UploadFile, user_id: int) -> Tuple[str, str, int]:
        """
        Save uploaded file to disk
        Returns: (filename, file_path, file_size)
        """
        
        # Validate file
        FileHandler.validate_file(file)
        
        # Generate unique filename
        filename = FileHandler.generate_filename(file.filename, user_id)
        file_path = os.path.join(settings.upload_dir, filename)
        
        # Ensure upload directory exists
        os.makedirs(settings.upload_dir, exist_ok=True)
        
        try:
            # Save file asynchronously
            content = await file.read()
            async with aiofiles.open(file_path, "wb") as buffer:
                await buffer.write(content)
                file_size = len(content)
            
            return filename, file_path, file_size
            
        except Exception as e:
            # Clean up if save failed
            if os.path.exists(file_path):
                os.remove(file_path)
            
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Could not save file: {str(e)}"
            )
    
    @staticmethod
    def delete_file(file_path: str) -> bool:
        """Delete file from disk"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False
        except Exception:
            return False
    
    @staticmethod
    def get_file_info(file_path: str) -> Optional[Dict[str, Any]]:
        """Get file information"""
        try:
            if not os.path.exists(file_path):
                return None
            
            stat = os.stat(file_path)
            return {
                "size": stat.st_size,
                "created": stat.st_ctime,
                "modified": stat.st_mtime,
                "extension": Path(file_path).suffix.lower()
            }
        except Exception:
            logger.warning(f"Failed to get file info for {file_path}", exc_info=True)
            return None
    
    @staticmethod
    def create_export_path(filename: str) -> str:
        """Create path for export files"""
        os.makedirs(settings.export_dir, exist_ok=True)
        return os.path.join(settings.export_dir, filename)
    
    @staticmethod
    def cleanup_old_files(directory: str, max_age_days: int = 7) -> int:
        """Clean up old files"""
        import time
        
        if not os.path.exists(directory):
            return 0
        
        current_time = time.time()
        max_age_seconds = max_age_days * 24 * 60 * 60
        deleted_count = 0
        
        try:
            for filename in os.listdir(directory):
                file_path = os.path.join(directory, filename)
                
                if os.path.isfile(file_path):
                    file_age = current_time - os.path.getctime(file_path)
                    
                    if file_age > max_age_seconds:
                        os.remove(file_path)
                        deleted_count += 1
        
        except Exception:
            logger.warning(f"Error during cleanup of {directory}", exc_info=True)
        
        return deleted_count
