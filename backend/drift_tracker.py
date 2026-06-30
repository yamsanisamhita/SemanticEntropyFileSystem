from typing import Dict, List, Optional
from datetime import datetime
import numpy as np
import logging
from models import DriftRecord

logger = logging.getLogger(__name__)

class DriftTracker:
    """Track semantic drift of files over time."""
    
    def __init__(self):
        self.embedding_history: Dict[str, List[tuple]] = {}  # file_id -> [(timestamp, embedding)]
        self.cluster_history: Dict[str, List[tuple]] = {}    # file_id -> [(timestamp, cluster_id)]
        self.drift_records: List[DriftRecord] = []
    
    def record_embedding(self, file_id: str, embedding: np.ndarray):
        """Record embedding for drift tracking."""
        timestamp = datetime.now()
        
        if file_id not in self.embedding_history:
            self.embedding_history[file_id] = []
        
        self.embedding_history[file_id].append((timestamp, embedding.copy()))
        
        # Keep only last 10 embeddings
        if len(self.embedding_history[file_id]) > 10:
            self.embedding_history[file_id] = self.embedding_history[file_id][-10:]
    
    def record_cluster_change(self, file_id: str, cluster_id: int):
        """Record cluster assignment change."""
        timestamp = datetime.now()
        
        if file_id not in self.cluster_history:
            self.cluster_history[file_id] = []
        
        # Check if cluster actually changed
        previous_cluster = None
        if self.cluster_history[file_id]:
            previous_cluster = self.cluster_history[file_id][-1][1]
        
        if previous_cluster != cluster_id:
            self.cluster_history[file_id].append((timestamp, cluster_id))
            
            # Calculate embedding drift
            drift_magnitude = self._calculate_drift(file_id)
            
            # Create drift record
            record = DriftRecord(
                file_id=file_id,
                timestamp=timestamp,
                previous_cluster=previous_cluster,
                current_cluster=cluster_id,
                embedding_drift=drift_magnitude
            )
            
            self.drift_records.append(record)
            
            # Keep only last 100 records
            if len(self.drift_records) > 100:
                self.drift_records = self.drift_records[-100:]
            
            logger.info(f"Cluster change detected for {file_id}: {previous_cluster} -> {cluster_id}, drift: {drift_magnitude:.4f}")
    
    def _calculate_drift(self, file_id: str) -> float:
        """Calculate embedding drift magnitude."""
        if file_id not in self.embedding_history:
            return 0.0
        
        history = self.embedding_history[file_id]
        
        if len(history) < 2:
            return 0.0
        
        # Compare latest embedding with previous
        _, latest_emb = history[-1]
        _, previous_emb = history[-2]
        
        # Calculate Euclidean distance
        drift = np.linalg.norm(latest_emb - previous_emb)
        
        return float(drift)
    
    def get_drift_history(self, file_id: str) -> List[DriftRecord]:
        """Get drift history for a specific file."""
        return [
            record for record in self.drift_records
            if record.file_id == file_id
        ]
    
    def get_cluster_history(self, file_id: str) -> List[tuple]:
        """Get cluster assignment history for a file."""
        return self.cluster_history.get(file_id, [])
    
    def get_all_drift_records(self) -> List[DriftRecord]:
        """Get all drift records."""
        return self.drift_records
    
    def get_recent_drifts(self, limit: int = 10) -> List[DriftRecord]:
        """Get most recent drift records."""
        return sorted(
            self.drift_records,
            key=lambda x: x.timestamp,
            reverse=True
        )[:limit]
