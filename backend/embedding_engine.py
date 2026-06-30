from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Dict
import logging
from config import settings

logger = logging.getLogger(__name__)

class EmbeddingEngine:
    """Generate and manage semantic embeddings for file content."""
    
    def __init__(self):
        logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
        self.model = SentenceTransformer(settings.EMBEDDING_MODEL)
        self.embeddings_cache: Dict[str, np.ndarray] = {}
        
    def generate_embedding(self, text: str) -> np.ndarray:
        """Generate embedding for a single text."""
        if not text or len(text.strip()) == 0:
            # Return zero vector for empty text
            return np.zeros(self.model.get_sentence_embedding_dimension())
        
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding
    
    def generate_embeddings_batch(self, texts: List[str]) -> List[np.ndarray]:
        """Generate embeddings for multiple texts efficiently."""
        if not texts:
            return []
        
        # Filter out empty texts but keep track of indices
        valid_texts = []
        valid_indices = []
        
        for i, text in enumerate(texts):
            if text and len(text.strip()) > 0:
                valid_texts.append(text)
                valid_indices.append(i)
        
        if not valid_texts:
            dim = self.model.get_sentence_embedding_dimension()
            return [np.zeros(dim) for _ in texts]
        
        # Generate embeddings for valid texts
        embeddings = self.model.encode(
            valid_texts,
            batch_size=settings.BATCH_SIZE,
            convert_to_numpy=True,
            show_progress_bar=False
        )
        
        # Reconstruct full list with zeros for empty texts
        dim = self.model.get_sentence_embedding_dimension()
        result = [np.zeros(dim) for _ in texts]
        
        for idx, embedding in zip(valid_indices, embeddings):
            result[idx] = embedding
        
        return result
    
    def update_cache(self, file_id: str, embedding: np.ndarray):
        """Update the embeddings cache."""
        self.embeddings_cache[file_id] = embedding
    
    def get_cached_embedding(self, file_id: str) -> np.ndarray:
        """Retrieve cached embedding."""
        return self.embeddings_cache.get(file_id)
    
    def remove_from_cache(self, file_id: str):
        """Remove embedding from cache."""
        if file_id in self.embeddings_cache:
            del self.embeddings_cache[file_id]
    
    def get_all_embeddings(self) -> Dict[str, np.ndarray]:
        """Get all cached embeddings."""
        return self.embeddings_cache
    
    def cosine_similarity(self, emb1: np.ndarray, emb2: np.ndarray) -> float:
        """Calculate cosine similarity between two embeddings."""
        if emb1 is None or emb2 is None:
            return 0.0
        
        # Normalize vectors
        norm1 = np.linalg.norm(emb1)
        norm2 = np.linalg.norm(emb2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return float(np.dot(emb1, emb2) / (norm1 * norm2))
    
    def compute_similarity_matrix(self, file_ids: List[str]) -> np.ndarray:
        """Compute pairwise similarity matrix for all files."""
        n = len(file_ids)
        similarity_matrix = np.zeros((n, n))
        
        for i in range(n):
            for j in range(i, n):
                emb_i = self.embeddings_cache.get(file_ids[i])
                emb_j = self.embeddings_cache.get(file_ids[j])
                
                if emb_i is not None and emb_j is not None:
                    sim = self.cosine_similarity(emb_i, emb_j)
                    similarity_matrix[i, j] = sim
                    similarity_matrix[j, i] = sim
        
        return similarity_matrix
