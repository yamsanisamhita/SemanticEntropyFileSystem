from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime

class FileMetadata(BaseModel):
    file_id: str
    filename: str
    filepath: str
    size: int
    modified_time: datetime
    content_preview: str = ""
    cluster_id: Optional[int] = None
    entropy_score: Optional[float] = None
    centrality: Optional[float] = None

class ClusterInfo(BaseModel):
    cluster_id: int
    name: str
    summary: str
    file_count: int
    keywords: List[str] = []
    files: List[str] = []

class GraphNode(BaseModel):
    id: str
    label: str
    cluster: Optional[int] = None
    centrality: float = 0.0
    entropy: Optional[float] = None

class GraphEdge(BaseModel):
    source: str
    target: str
    weight: float

class GraphData(BaseModel):
    nodes: List[GraphNode]
    edges: List[GraphEdge]

class EntropyData(BaseModel):
    file_id: str
    entropy_score: float
    cluster_distribution: Dict[int, float]
    is_bridge: bool

class DriftRecord(BaseModel):
    file_id: str
    timestamp: datetime
    previous_cluster: Optional[int]
    current_cluster: Optional[int]
    embedding_drift: float
    
class FileResponse(BaseModel):
    files: List[FileMetadata]
    total: int

class ClusterResponse(BaseModel):
    clusters: List[ClusterInfo]
    total: int
