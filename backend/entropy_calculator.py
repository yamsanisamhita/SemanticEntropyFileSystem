import numpy as np
from typing import Dict, List, Tuple
import logging
from config import settings

logger = logging.getLogger(__name__)

class EntropyCalculator:
    """Calculate semantic entropy for files across clusters."""
    
    def __init__(self):
        self.entropy_scores: Dict[str, float] = {}
        self.cluster_distributions: Dict[str, Dict[int, float]] = {}
    
    def calculate_entropy(
        self,
        file_ids: List[str],
        embeddings: Dict[str, np.ndarray],
        cluster_assignments: Dict[str, int],
        clusters: Dict[int, List[str]]
    ) -> Dict[str, float]:
        """Calculate entropy score for each file."""
        
        # Calculate cluster centroids
        cluster_centroids = self._calculate_centroids(clusters, embeddings)
        
        for file_id in file_ids:
            embedding = embeddings.get(file_id)
            
            if embedding is None:
                self.entropy_scores[file_id] = 0.0
                self.cluster_distributions[file_id] = {}
                continue
            
            # Calculate similarity to each cluster centroid
            similarities = {}
            
            for cluster_id, centroid in cluster_centroids.items():
                if centroid is not None:
                    sim = self._cosine_similarity(embedding, centroid)
                    similarities[cluster_id] = max(0.0, sim)  # Ensure non-negative
            
            if not similarities:
                self.entropy_scores[file_id] = 0.0
                self.cluster_distributions[file_id] = {}
                continue
            
            # Normalize to probability distribution
            total = sum(similarities.values())
            
            if total == 0:
                self.entropy_scores[file_id] = 0.0
                self.cluster_distributions[file_id] = {}
                continue
            
            distribution = {cid: sim / total for cid, sim in similarities.items()}
            self.cluster_distributions[file_id] = distribution
            
            # Calculate Shannon entropy
            entropy = self._shannon_entropy(list(distribution.values()))
            self.entropy_scores[file_id] = entropy
        
        logger.info(f"Calculated entropy for {len(file_ids)} files")
        
        return self.entropy_scores
    
    def _calculate_centroids(
        self,
        clusters: Dict[int, List[str]],
        embeddings: Dict[str, np.ndarray]
    ) -> Dict[int, np.ndarray]:
        """Calculate centroid for each cluster."""
        centroids = {}
        
        for cluster_id, file_ids in clusters.items():
            cluster_embeddings = []
            
            for file_id in file_ids:
                emb = embeddings.get(file_id)
                if emb is not None:
                    cluster_embeddings.append(emb)
            
            if cluster_embeddings:
                centroid = np.mean(cluster_embeddings, axis=0)
                centroids[cluster_id] = centroid
            else:
                centroids[cluster_id] = None
        
        return centroids
    
    def _cosine_similarity(self, emb1: np.ndarray, emb2: np.ndarray) -> float:
        """Calculate cosine similarity."""
        norm1 = np.linalg.norm(emb1)
        norm2 = np.linalg.norm(emb2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return float(np.dot(emb1, emb2) / (norm1 * norm2))
    
    def _shannon_entropy(self, probabilities: List[float]) -> float:
        """Calculate Shannon entropy."""
        entropy = 0.0
        
        for p in probabilities:
            if p > 0:
                entropy -= p * np.log2(p)
        
        return entropy
    
    def get_entropy(self, file_id: str) -> float:
        """Get entropy score for a file."""
        return self.entropy_scores.get(file_id, 0.0)
    
    def get_distribution(self, file_id: str) -> Dict[int, float]:
        """Get cluster distribution for a file."""
        return self.cluster_distributions.get(file_id, {})
    
    def is_bridge_file(self, file_id: str) -> bool:
        """Check if file is a bridge file (high entropy)."""
        entropy = self.get_entropy(file_id)
        return entropy >= settings.ENTROPY_THRESHOLD
    
    def get_bridge_files(self) -> List[str]:
        """Get all bridge files."""
        return [
            file_id for file_id, entropy in self.entropy_scores.items()
            if entropy >= settings.ENTROPY_THRESHOLD
        ]
    
    def get_multi_cluster_membership(self, file_id: str, threshold: float = 0.2) -> List[int]:
        """Get clusters where file has significant membership."""
        distribution = self.get_distribution(file_id)
        
        return [
            cluster_id for cluster_id, prob in distribution.items()
            if prob >= threshold
        ]
