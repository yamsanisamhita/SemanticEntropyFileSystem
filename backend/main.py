from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
import asyncio
from pathlib import Path
from datetime import datetime
import hashlib

from config import settings
from models import (
    FileMetadata, FileResponse, ClusterInfo, ClusterResponse,
    GraphData, GraphNode, GraphEdge, EntropyData
)
from content_processor import ContentProcessor
from embedding_engine import EmbeddingEngine
from file_monitor import FileMonitor
from storage import storage
from graph_builder import GraphBuilder
from clustering_engine import ClusteringEngine
from cluster_naming import ClusterNaming
from entropy_calculator import EntropyCalculator
from symlink_manager import SymlinkManager
from drift_tracker import DriftTracker

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global instances
embedding_engine: EmbeddingEngine = None
file_monitor: FileMonitor = None
content_processor = ContentProcessor()
graph_builder = GraphBuilder()
clustering_engine = ClusteringEngine()
cluster_naming = ClusterNaming()
entropy_calculator = EntropyCalculator()
symlink_manager = SymlinkManager()
drift_tracker = DriftTracker()

# WebSocket connections
active_connections: list[WebSocket] = []

# Processing lock
processing_lock = asyncio.Lock()


def generate_file_id(filepath: str) -> str:
    """Generate unique file ID from filepath."""
    return hashlib.md5(filepath.encode()).hexdigest()


async def recompute_clusters():
    """Recompute clusters and update all derived data."""
    async with processing_lock:
        try:
            file_ids = storage.get_all_file_ids()
            
            if len(file_ids) < 2:
                logger.info("Not enough files for clustering")
                return
            
            logger.info(f"Recomputing clusters for {len(file_ids)} files")
            
            # Get embeddings
            embeddings = embedding_engine.get_all_embeddings()
            
            # Build graph
            graph = graph_builder.build_graph(file_ids, embeddings)
            
            # Perform clustering (using Louvain on graph)
            cluster_assignments = clustering_engine.cluster_louvain(graph)
            
            # Get all clusters
            clusters = clustering_engine.get_all_clusters()
            
            # Generate cluster names
            file_contents = {fid: storage.get_content(fid) for fid in file_ids}
            cluster_names_dict = cluster_naming.generate_cluster_names(clusters, file_contents)
            
            # Calculate entropy
            entropy_scores = entropy_calculator.calculate_entropy(
                file_ids, embeddings, cluster_assignments, clusters
            )
            
            # Get bridge files
            bridge_files = entropy_calculator.get_bridge_files()
            
            # Update file metadata
            for file_id in file_ids:
                cluster_id = cluster_assignments.get(file_id)
                entropy = entropy_scores.get(file_id, 0.0)
                centrality = graph_builder.get_centrality(file_id)
                
                storage.update_file_metadata(
                    file_id,
                    cluster_id=cluster_id,
                    entropy_score=entropy,
                    centrality=centrality
                )
                
                # Track drift
                drift_tracker.record_cluster_change(file_id, cluster_id)
            
            # Update symlinks
            file_paths = {fid: storage.get_file(fid).filepath for fid in file_ids}
            symlink_manager.update_symlinks(
                cluster_assignments,
                cluster_names_dict,
                file_paths,
                bridge_files
            )
            
            logger.info("Cluster recomputation complete")
            
            # Broadcast update
            await broadcast_update({
                "type": "clusters_updated",
                "num_clusters": len(clusters),
                "num_files": len(file_ids)
            })
            
        except Exception as e:
            logger.error(f"Error recomputing clusters: {e}", exc_info=True)


async def process_file(filepath: str, event_type: str):
    """Process a file when it's created or modified."""
    try:
        file_path = Path(filepath)
        
        if event_type == "deleted":
            file_id = generate_file_id(filepath)
            storage.remove_file(file_id)
            embedding_engine.remove_from_cache(file_id)
            graph_builder.remove_node(file_id)
            logger.info(f"Removed file: {filepath}")
            
            # Recompute clusters
            await recompute_clusters()
            
            await broadcast_update({"type": "file_deleted", "file_id": file_id})
            return
        
        # Check if file exists
        if not file_path.exists():
            logger.warning(f"File does not exist: {filepath}")
            return
        
        # Extract content
        logger.info(f"Processing file: {filepath}")
        content = content_processor.extract_text(file_path)
        
        if content is None:
            logger.warning(f"Could not extract content from: {filepath}")
            return
        
        # Clean content
        cleaned_content = content_processor.clean_text(content)
        
        if not cleaned_content:
            logger.warning(f"Empty content after cleaning: {filepath}")
            return
        
        # Generate embedding
        embedding = embedding_engine.generate_embedding(cleaned_content)
        
        # Create file metadata
        file_id = generate_file_id(filepath)
        file_stat = file_path.stat()
        
        metadata = FileMetadata(
            file_id=file_id,
            filename=file_path.name,
            filepath=str(file_path),
            size=file_stat.st_size,
            modified_time=datetime.fromtimestamp(file_stat.st_mtime),
            content_preview=content_processor.get_preview(cleaned_content)
        )
        
        # Store in memory
        storage.add_file(file_id, metadata, cleaned_content)
        embedding_engine.update_cache(file_id, embedding)
        
        # Track embedding
        drift_tracker.record_embedding(file_id, embedding)
        
        logger.info(f"Successfully processed: {filepath}")
        
        # Recompute clusters
        await recompute_clusters()
        
        # Broadcast update
        await broadcast_update({
            "type": "file_added" if event_type == "created" else "file_modified",
            "file_id": file_id,
            "filename": metadata.filename
        })
        
    except Exception as e:
        logger.error(f"Error processing file {filepath}: {e}", exc_info=True)


def on_file_change(filepath: str, event_type: str):
    """Callback for file system changes."""
    asyncio.create_task(process_file(filepath, event_type))


async def scan_existing_files():
    """Scan and process all existing files in the directory."""
    logger.info("Scanning existing files...")
    
    files_dir = settings.ORIGINAL_FILES_DIR
    
    pdf_files = list(files_dir.rglob("*.pdf"))
    txt_files = list(files_dir.rglob("*.txt"))
    
    all_files = pdf_files + txt_files
    
    logger.info(f"Found {len(all_files)} files to process")
    
    for file_path in all_files:
        await process_file(str(file_path), "created")
    
    logger.info("Finished scanning existing files")


async def broadcast_update(message: dict):
    """Broadcast update to all connected WebSocket clients."""
    disconnected = []
    
    for connection in active_connections:
        try:
            await connection.send_json(message)
        except Exception as e:
            logger.error(f"Error broadcasting to client: {e}")
            disconnected.append(connection)
    
    for connection in disconnected:
        active_connections.remove(connection)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    global embedding_engine, file_monitor
    
    logger.info("Starting SEFS backend...")
    
    # Initialize embedding engine
    embedding_engine = EmbeddingEngine()
    
    # Scan existing files
    await scan_existing_files()
    
    # Start file monitor
    file_monitor = FileMonitor(on_file_change)
    file_monitor.start()
    
    # Start periodic event flushing
    async def flush_events_periodically():
        while True:
            await asyncio.sleep(settings.UPDATE_INTERVAL)
            file_monitor.flush_events()
    
    flush_task = asyncio.create_task(flush_events_periodically())
    
    logger.info("SEFS backend started successfully")
    
    yield
    
    logger.info("Shutting down SEFS backend...")
    flush_task.cancel()
    
    if file_monitor:
        file_monitor.stop()
    
    logger.info("SEFS backend shut down")


# Create FastAPI app
app = FastAPI(
    title="Semantic Entropy File System",
    description="Self-organizing semantic file manager",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "Semantic Entropy File System",
        "version": "1.0.0",
        "status": "running",
        "files_count": len(storage.get_all_files()),
        "clusters_count": clustering_engine.num_clusters
    }


@app.get("/files", response_model=FileResponse)
async def get_files():
    """Get all files with metadata."""
    files = storage.get_all_files()
    
    return FileResponse(
        files=files,
        total=len(files)
    )


@app.get("/files/{file_id}")
async def get_file(file_id: str):
    """Get specific file metadata and content."""
    metadata = storage.get_file(file_id)
    
    if not metadata:
        return {"error": "File not found"}, 404
    
    content = storage.get_content(file_id)
    
    return {
        "metadata": metadata,
        "content": content
    }


@app.get("/clusters", response_model=ClusterResponse)
async def get_clusters():
    """Get all clusters with metadata."""
    clusters_dict = clustering_engine.get_all_clusters()
    
    cluster_list = []
    
    for cluster_id, file_ids in clusters_dict.items():
        cluster_info = ClusterInfo(
            cluster_id=cluster_id,
            name=cluster_naming.get_cluster_name(cluster_id),
            summary=cluster_naming.get_cluster_summary(cluster_id),
            file_count=len(file_ids),
            keywords=cluster_naming.get_cluster_keywords(cluster_id),
            files=file_ids
        )
        cluster_list.append(cluster_info)
    
    return ClusterResponse(
        clusters=cluster_list,
        total=len(cluster_list)
    )


@app.get("/graph", response_model=GraphData)
async def get_graph():
    """Get graph data for visualization."""
    graph_data = graph_builder.get_graph_data()
    
    nodes = []
    for node_data in graph_data['nodes']:
        file_id = node_data['id']
        metadata = storage.get_file(file_id)
        
        node = GraphNode(
            id=file_id,
            label=metadata.filename if metadata else file_id,
            cluster=metadata.cluster_id if metadata else None,
            centrality=node_data['centrality'],
            entropy=metadata.entropy_score if metadata else None
        )
        nodes.append(node)
    
    edges = [
        GraphEdge(
            source=edge['source'],
            target=edge['target'],
            weight=edge['weight']
        )
        for edge in graph_data['edges']
    ]
    
    return GraphData(nodes=nodes, edges=edges)


@app.get("/entropy")
async def get_entropy_data():
    """Get entropy data for all files."""
    file_ids = storage.get_all_file_ids()
    
    entropy_list = []
    
    for file_id in file_ids:
        entropy_score = entropy_calculator.get_entropy(file_id)
        distribution = entropy_calculator.get_distribution(file_id)
        is_bridge = entropy_calculator.is_bridge_file(file_id)
        
        entropy_data = EntropyData(
            file_id=file_id,
            entropy_score=entropy_score,
            cluster_distribution=distribution,
            is_bridge=is_bridge
        )
        entropy_list.append(entropy_data)
    
    return {
        "entropy_data": entropy_list,
        "bridge_files": entropy_calculator.get_bridge_files()
    }


@app.get("/drift")
async def get_drift_data():
    """Get semantic drift tracking data."""
    recent_drifts = drift_tracker.get_recent_drifts(limit=20)
    
    return {
        "recent_drifts": recent_drifts,
        "total_records": len(drift_tracker.get_all_drift_records())
    }


@app.get("/drift/{file_id}")
async def get_file_drift(file_id: str):
    """Get drift history for a specific file."""
    drift_history = drift_tracker.get_drift_history(file_id)
    cluster_history = drift_tracker.get_cluster_history(file_id)
    
    return {
        "file_id": file_id,
        "drift_history": drift_history,
        "cluster_history": cluster_history
    }


@app.post("/recompute")
async def trigger_recompute():
    """Manually trigger cluster recomputation."""
    await recompute_clusters()
    return {"status": "success", "message": "Clusters recomputed"}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates."""
    await websocket.accept()
    active_connections.append(websocket)
    
    logger.info(f"WebSocket client connected. Total connections: {len(active_connections)}")
    
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        active_connections.remove(websocket)
        logger.info(f"WebSocket client disconnected. Total connections: {len(active_connections)}")


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True,
        log_level="info"
    )
