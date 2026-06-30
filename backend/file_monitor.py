import time
import logging
from pathlib import Path
from typing import Callable, Set
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileSystemEvent
from config import settings

logger = logging.getLogger(__name__)

class FileChangeHandler(FileSystemEventHandler):
    """Handle file system events for PDF and TXT files."""
    
    def __init__(self, on_change_callback: Callable[[str, str], None]):
        """
        Initialize handler.
        
        Args:
            on_change_callback: Function to call when file changes (filepath, event_type)
        """
        super().__init__()
        self.on_change_callback = on_change_callback
        self.debounce_time = 1.0  # seconds
        self.pending_events: dict = {}
        self.supported_extensions = {'.pdf', '.txt'}
    
    def _is_supported_file(self, filepath: str) -> bool:
        """Check if file extension is supported."""
        path = Path(filepath)
        return path.suffix.lower() in self.supported_extensions
    
    def _should_ignore(self, filepath: str) -> bool:
        """Check if file should be ignored."""
        path = Path(filepath)
        
        # Ignore files in semantic_view directory
        try:
            path.relative_to(settings.SEMANTIC_VIEW_DIR)
            return True
        except ValueError:
            pass
        
        # Ignore hidden files and temporary files
        if path.name.startswith('.') or path.name.startswith('~'):
            return True
        
        return False
    
    def _process_event(self, event: FileSystemEvent, event_type: str):
        """Process a file system event with debouncing."""
        if event.is_directory:
            return
        
        filepath = event.src_path
        
        if not self._is_supported_file(filepath) or self._should_ignore(filepath):
            return
        
        # Debounce: store event and process after delay
        current_time = time.time()
        
        if filepath in self.pending_events:
            # Update existing pending event
            self.pending_events[filepath] = (event_type, current_time)
        else:
            # New event
            self.pending_events[filepath] = (event_type, current_time)
            logger.info(f"File {event_type}: {filepath}")
    
    def on_created(self, event: FileSystemEvent):
        """Handle file creation."""
        self._process_event(event, "created")
    
    def on_modified(self, event: FileSystemEvent):
        """Handle file modification."""
        self._process_event(event, "modified")
    
    def on_deleted(self, event: FileSystemEvent):
        """Handle file deletion."""
        self._process_event(event, "deleted")
    
    def on_moved(self, event: FileSystemEvent):
        """Handle file move/rename."""
        if hasattr(event, 'dest_path'):
            self._process_event(event, "moved")
    
    def flush_pending_events(self):
        """Process all pending events that have exceeded debounce time."""
        current_time = time.time()
        processed = []
        
        for filepath, (event_type, timestamp) in self.pending_events.items():
            if current_time - timestamp >= self.debounce_time:
                try:
                    self.on_change_callback(filepath, event_type)
                    processed.append(filepath)
                except Exception as e:
                    logger.error(f"Error processing {filepath}: {e}")
                    processed.append(filepath)
        
        # Remove processed events
        for filepath in processed:
            del self.pending_events[filepath]


class FileMonitor:
    """Monitor file system for changes to PDF and TXT files."""
    
    def __init__(self, on_change_callback: Callable[[str, str], None]):
        """
        Initialize file monitor.
        
        Args:
            on_change_callback: Function to call when file changes
        """
        self.handler = FileChangeHandler(on_change_callback)
        self.observer = Observer()
        self.is_running = False
    
    def start(self):
        """Start monitoring the file system."""
        watch_path = str(settings.ORIGINAL_FILES_DIR)
        
        logger.info(f"Starting file monitor on: {watch_path}")
        
        # Schedule observer
        self.observer.schedule(
            self.handler,
            watch_path,
            recursive=True
        )
        
        self.observer.start()
        self.is_running = True
        
        logger.info("File monitor started successfully")
    
    def stop(self):
        """Stop monitoring the file system."""
        if self.is_running:
            logger.info("Stopping file monitor...")
            self.observer.stop()
            self.observer.join()
            self.is_running = False
            logger.info("File monitor stopped")
    
    def flush_events(self):
        """Flush pending debounced events."""
        self.handler.flush_pending_events()
