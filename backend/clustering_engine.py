import hdbscan
import numpy as np
from typing import Dict, List, Optional
import logging
from config import settings
import community.community_louvain as community_louvain
import networkx as nx

logger = logging.getLogger(__name__)

class ClusteringEngine:
    """Perform graph-based clustering on files."""
    
    def __init__(self):
        self.cluster_assignments: Dict[str, int] = {}
        self.num_clusters: int = 0
    
    def cluster_hdbscan(self, file_ids: List[str], embeddings: Dict[str, np.ndarray]) -> Dict[str, int]:
        """Cluster using HDBSCAN on embeddings."""
        if len(file_ids) < settings.MIN_CLUSTER_SIZE:
            logger.warning("Not enough files for clustering")
            # Assign all to cluster 0
            self.cluster_assignments = {fid: 0 for fid in file_ids}
            self.num_clusters = 1
            return self.cluster_assignments
        
        # Prepare embedding matrix
        embedding_matrix = []
        valid_file_ids = []
        
        for file_id in file_ids:
            emb = embeddings.get(file_id)
            if emb is not None:
                embedding_matrix.append(emb)
                valid_file_ids.append(file_id)
        
        if len(embedding_matrix) < settings.MIN_CLUSTER_SIZE:
            logger.warning("Not enough valid embeddings for clustering")
            self.cluster_assignments = {fid: 0 for fid in file_ids}
            self.num_clusters = 1
            return self.cluster_assignments
        
        embedding_matrix = np.array(embedding_matrix)
        
        # Perform HDBSCAN clustering
        clusterer = hdbscan.HDBSCAN(
            min_cluster_size=settings.MIN_CLUSTER_SIZE,
            min_samples=settings.MIN_SAMPLES,
            metric='euclidean'
        )
        
        labels = clusterer.fit_predict(embedding_matrix)
        
        # Map labels to file IDs
        self.cluster_assignments = {}
        
        for file_id, label in zip(valid_file_ids, labels):
            # HDBSCAN uses -1 for noise, convert to separate clusters
            if label == -1:
                # Assign noise points to their own cluster
                self.cluster_assignments[file_id] = -1
            else:
                self.cluster_assignments[file_id] = int(label)
        
        # Count unique clusters (excluding noise)
        unique_clusters = set(label for label in labels if label != -1)
        self.num_clusters = len(unique_clusters)
        
        logger.info(f"HDBSCAN clustering: {self.num_clusters} clusters, {sum(1 for l in labels if l == -1)} noise points")
        
        return self.cluster_assignments
    
    def cluster_louvain(self, graph: nx.Graph) -> Dict[str, int]:
        """Cluster using Louvain community detection on graph."""
        if graph.number_of_nodes() < 2:
            logger.warning("Not enough nodes for Louvain clustering")
            self.cluster_assignments = {node: 0 for node in graph.nodes()}
            self.num_clusters = 1
            return self.cluster_assignments
        
        # Perform Louvain community detection
        try:
            partition = community_louvain.best_partition(graph, weight='weight')
            
            self.cluster_assignments = partition
            self.num_clusters = len(set(partition.values()))
            
            logger.info(f"Louvain clustering: {self.num_clusters} communities")
            
            return self.cluster_assignments
        
        except Exception as e:
            logger.error(f"Error in Louvain clustering: {e}")
            # Fallback: assign all to one cluster
            self.cluster_assignments = {node: 0 for node in graph.nodes()}
            self.num_clusters = 1
            return self.cluster_assignments
    
    def get_cluster(self, file_id: str) -> Optional[int]:
        """Get cluster assignment for a file."""
        return self.cluster_assignments.get(file_id)
    
    def get_cluster_members(self, cluster_id: int) -> List[str]:
        """Get all files in a cluster."""
        return [
            file_id for file_id, cid in self.cluster_assignments.items()
            if cid == cluster_id
        ]
    
    def get_all_clusters(self) -> Dict[int, List[str]]:
        """Get all clusters with their members."""
        clusters = {}
        
        for file_id, cluster_id in self.cluster_assignments.items():
            if cluster_id not in clusters:
                clusters[cluster_id] = []
            clusters[cluster_id].append(file_id)
        
        return clusters
