import os
import shutil
from pathlib import Path
from typing import Dict, List, Set
import logging
from config import settings

logger = logging.getLogger(__name__)

class SymlinkManager:
    """Manage file copying for semantic view organization."""
    
    def __init__(self):
        self.semantic_view_dir = settings.SEMANTIC_VIEW_DIR
        self.current_structure: Dict[str, Set[str]] = {}  # cluster_name -> set of file_ids
    
    def update_symlinks(
        self,
        cluster_assignments: Dict[str, int],
        cluster_names: Dict[int, str],
        file_paths: Dict[str, str],
        bridge_files: List[str]
    ):
        """Update file organization to match current clusters."""
        
        # Clear old structure
        self._clear_semantic_view()
        
        # Group files by cluster
        clusters = {}
        for file_id, cluster_id in cluster_assignments.items():
            cluster_name = cluster_names.get(cluster_id, f"Cluster_{cluster_id}")
            
            if cluster_name not in clusters:
                clusters[cluster_name] = []
            
            clusters[cluster_name].append(file_id)
        
        # Create cluster directories and copy files
        for cluster_name, file_ids in clusters.items():
            self._create_cluster_directory(cluster_name, file_ids, file_paths)
        
        # Handle bridge files
        if bridge_files:
            self._create_bridge_directory(bridge_files, file_paths, cluster_assignments, cluster_names)
        
        logger.info(f"Updated file organization for {len(clusters)} clusters")
    
    def _clear_semantic_view(self):
        """Clear all existing files and directories in semantic view."""
        if not self.semantic_view_dir.exists():
            self.semantic_view_dir.mkdir(parents=True, exist_ok=True)
            return
        
        # Remove all subdirectories
        for item in self.semantic_view_dir.iterdir():
            if item.is_dir():
                self._remove_directory_recursive(item)
        
        logger.debug("Cleared semantic view directory")
    
    def _remove_directory_recursive(self, directory: Path):
        """Recursively remove directory and its contents."""
        for item in directory.iterdir():
            if item.is_symlink() or item.is_file():
                item.unlink()
            elif item.is_dir():
                self._remove_directory_recursive(item)
        
        directory.rmdir()
    
    def _create_cluster_directory(
        self,
        cluster_name: str,
        file_ids: List[str],
        file_paths: Dict[str, str]
    ):
        """Create directory for a cluster with copied files."""
        
        # Sanitize cluster name for filesystem
        safe_name = self._sanitize_name(cluster_name)
        cluster_dir = self.semantic_view_dir / safe_name
        
        # Create directory
        cluster_dir.mkdir(parents=True, exist_ok=True)
        
        # Copy files
        for file_id in file_ids:
            filepath = file_paths.get(file_id)
            
            if filepath and Path(filepath).exists():
                self._copy_file(filepath, cluster_dir)
    
    def _create_bridge_directory(
        self,
        bridge_files: List[str],
        file_paths: Dict[str, str],
        cluster_assignments: Dict[str, int],
        cluster_names: Dict[int, str]
    ):
        """Create Bridge directory for high-entropy files."""
        
        bridge_dir = self.semantic_view_dir / "Bridge"
        bridge_dir.mkdir(parents=True, exist_ok=True)
        
        for file_id in bridge_files:
            filepath = file_paths.get(file_id)
            
            if filepath and Path(filepath).exists():
                self._copy_file(filepath, bridge_dir)
        
        logger.info(f"Created Bridge directory with {len(bridge_files)} files")
    
    def _copy_file(self, source_path: str, target_dir: Path):
        """Copy file to target directory."""
        source = Path(source_path)
        
        if not source.exists():
            logger.warning(f"Source file does not exist: {source_path}")
            return
        
        # Copy file with same filename
        target_path = target_dir / source.name
        
        # Handle name conflicts
        counter = 1
        while target_path.exists():
            stem = source.stem
            suffix = source.suffix
            target_path = target_dir / f"{stem}_{counter}{suffix}"
            counter += 1
        
        try:
            # Copy file using shutil.copy2() to preserve metadata
            shutil.copy2(source, target_path)
            logger.debug(f"Copied file: {source} -> {target_path}")
        
        except Exception as e:
            logger.error(f"Error copying file {source_path}: {e}")
    
    def _sanitize_name(self, name: str) -> str:
        """Sanitize cluster name for filesystem."""
        # Remove invalid characters
        invalid_chars = '<>:"/\\|?*'
        
        for char in invalid_chars:
            name = name.replace(char, '_')
        
        # Limit length
        max_length = 50
        if len(name) > max_length:
            name = name[:max_length]
        
        # Remove leading/trailing spaces and dots
        name = name.strip('. ')
        
        return name or "Unnamed"
