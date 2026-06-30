from typing import Dict, List, Optional
from pathlib import Path
from datetime import datetime
import logging
from models import FileMetadata

logger = logging.getLogger(__name__)

class InMemoryStorage:
    """In-memory storage for file metadata and processing state."""
    
    def __init__(self):
        self.files: Dict[str, FileMetadata] = {}
        self.file_contents: Dict[str, str] = {}
        
    def add_file(self, file_id: str, metadata: FileMetadata, content: str):
        """Add or update a file in storage."""
        self.files[file_id] = metadata
        self.file_contents[file_id] = content
        logger.debug(f"Added file to storage: {file_id}")
    
    def remove_file(self, file_id: str):
        """Remove a file from storage."""
        if file_id in self.files:
            del self.files[file_id]
        if file_id in self.file_contents:
            del self.file_contents[file_id]
        logger.debug(f"Removed file from storage: {file_id}")
    
    def get_file(self, file_id: str) -> Optional[FileMetadata]:
        """Get file metadata."""
        return self.files.get(file_id)
    
    def get_content(self, file_id: str) -> Optional[str]:
        """Get file content."""
        return self.file_contents.get(file_id)
    
    def get_all_files(self) -> List[FileMetadata]:
        """Get all file metadata."""
        return list(self.files.values())
    
    def get_all_file_ids(self) -> List[str]:
        """Get all file IDs."""
        return list(self.files.keys())
    
    def update_file_metadata(self, file_id: str, **kwargs):
        """Update specific fields of file metadata."""
        if file_id in self.files:
            for key, value in kwargs.items():
                if hasattr(self.files[file_id], key):
                    setattr(self.files[file_id], key, value)
    
    def file_exists(self, file_id: str) -> bool:
        """Check if file exists in storage."""
        return file_id in self.files
    
    def clear(self):
        """Clear all storage."""
        self.files.clear()
        self.file_contents.clear()
        logger.info("Storage cleared")
    
    def get_files_by_cluster(self, cluster_id: int) -> List[FileMetadata]:
        """Get all files in a specific cluster."""
        return [
            file for file in self.files.values()
            if file.cluster_id == cluster_id
        ]

# Global storage instance
storage = InMemoryStorage()
