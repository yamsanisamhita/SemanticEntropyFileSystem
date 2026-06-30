import networkx as nx
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging
from config import settings

logger = logging.getLogger(__name__)

class GraphBuilder:
    """Build and manage similarity graph for files."""
    
    def __init__(self):
        self.graph = nx.Graph()
        self.centrality_cache: Dict[str, float] = {}
    
    def build_graph(self, file_ids: List[str], embeddings: Dict[str, np.ndarray]) -> nx.Graph:
        """Build similarity graph from embeddings."""
        self.graph.clear()
        
        # Add nodes
        for file_id in file_ids:
            self.graph.add_node(file_id)
        
        # Add edges based on similarity
        n = len(file_ids)
        
        for i in range(n):
            for j in range(i + 1, n):
                file_i = file_ids[i]
                file_j = file_ids[j]
                
                emb_i = embeddings.get(file_i)
                emb_j = embeddings.get(file_j)
                
                if emb_i is not None and emb_j is not None:
                    similarity = self._cosine_similarity(emb_i, emb_j)
                    
                    if similarity >= settings.SIMILARITY_THRESHOLD:
                        self.graph.add_edge(file_i, file_j, weight=similarity)
        
        logger.info(f"Built graph with {self.graph.number_of_nodes()} nodes and {self.graph.number_of_edges()} edges")
        
        # Update centrality
        self._compute_centrality()
        
        return self.graph
    
    def _cosine_similarity(self, emb1: np.ndarray, emb2: np.ndarray) -> float:
        """Calculate cosine similarity."""
        norm1 = np.linalg.norm(emb1)
        norm2 = np.linalg.norm(emb2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return float(np.dot(emb1, emb2) / (norm1 * norm2))
    
    def _compute_centrality(self):
        """Compute centrality measures for nodes."""
        if self.graph.number_of_nodes() == 0:
            return
        
        try:
            # Degree centrality
            centrality = nx.degree_centrality(self.graph)
            self.centrality_cache = centrality
        except Exception as e:
            logger.error(f"Error computing centrality: {e}")
            self.centrality_cache = {node: 0.0 for node in self.graph.nodes()}
    
    def get_centrality(self, file_id: str) -> float:
        """Get centrality score for a file."""
        return self.centrality_cache.get(file_id, 0.0)
    
    def get_neighbors(self, file_id: str) -> List[Tuple[str, float]]:
        """Get neighbors of a node with similarity scores."""
        if file_id not in self.graph:
            return []
        
        neighbors = []
        for neighbor in self.graph.neighbors(file_id):
            weight = self.graph[file_id][neighbor].get('weight', 0.0)
            neighbors.append((neighbor, weight))
        
        return sorted(neighbors, key=lambda x: x[1], reverse=True)
    
    def get_graph_data(self) -> Dict:
        """Get graph data for visualization."""
        nodes = []
        edges = []
        
        for node in self.graph.nodes():
            nodes.append({
                'id': node,
                'centrality': self.get_centrality(node)
            })
        
        for source, target, data in self.graph.edges(data=True):
            edges.append({
                'source': source,
                'target': target,
                'weight': data.get('weight', 0.0)
            })
        
        return {
            'nodes': nodes,
            'edges': edges
        }
    
    def update_node(self, file_id: str, embedding: np.ndarray, all_embeddings: Dict[str, np.ndarray]):
        """Update a single node and its edges."""
        # Remove old edges
        if file_id in self.graph:
            self.graph.remove_node(file_id)
        
        # Add node
        self.graph.add_node(file_id)
        
        # Add new edges
        for other_id, other_emb in all_embeddings.items():
            if other_id != file_id:
                similarity = self._cosine_similarity(embedding, other_emb)
                
                if similarity >= settings.SIMILARITY_THRESHOLD:
                    self.graph.add_edge(file_id, other_id, weight=similarity)
        
        # Recompute centrality
        self._compute_centrality()
    
    def remove_node(self, file_id: str):
        """Remove a node from the graph."""
        if file_id in self.graph:
            self.graph.remove_node(file_id)
            self._compute_centrality()
