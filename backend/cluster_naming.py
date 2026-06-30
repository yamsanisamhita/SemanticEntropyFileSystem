import numpy as np
from typing import Dict, List
from collections import Counter
import logging
from sklearn.feature_extraction.text import TfidfVectorizer

logger = logging.getLogger(__name__)

class ClusterNaming:
    """Generate semantic names for clusters based on content."""
    
    def __init__(self):
        self.cluster_names: Dict[int, str] = {}
        self.cluster_summaries: Dict[int, str] = {}
        self.cluster_keywords: Dict[int, List[str]] = {}
    
    def generate_cluster_names(
        self,
        clusters: Dict[int, List[str]],
        file_contents: Dict[str, str]
    ) -> Dict[int, str]:
        """Generate semantic names for all clusters."""
        
        for cluster_id, file_ids in clusters.items():
            if cluster_id == -1:
                # Noise cluster
                self.cluster_names[cluster_id] = "Uncategorized"
                self.cluster_summaries[cluster_id] = "Files that don't fit into any cluster"
                self.cluster_keywords[cluster_id] = []
                continue
            
            # Get content for all files in cluster
            cluster_texts = []
            for file_id in file_ids:
                content = file_contents.get(file_id, "")
                if content:
                    cluster_texts.append(content)
            
            if not cluster_texts:
                self.cluster_names[cluster_id] = f"Cluster_{cluster_id}"
                self.cluster_summaries[cluster_id] = "Empty cluster"
                self.cluster_keywords[cluster_id] = []
                continue
            
            # Extract keywords using TF-IDF
            keywords = self._extract_keywords(cluster_texts, top_n=5)
            self.cluster_keywords[cluster_id] = keywords
            
            # Generate name from top keywords
            if keywords:
                name = self._generate_name_from_keywords(keywords)
                self.cluster_names[cluster_id] = name
                
                # Generate summary
                summary = f"Documents about {', '.join(keywords[:3])}"
                self.cluster_summaries[cluster_id] = summary
            else:
                self.cluster_names[cluster_id] = f"Cluster_{cluster_id}"
                self.cluster_summaries[cluster_id] = f"Cluster with {len(file_ids)} files"
        
        logger.info(f"Generated names for {len(clusters)} clusters")
        
        return self.cluster_names
    
    def _extract_keywords(self, texts: List[str], top_n: int = 5) -> List[str]:
        """Extract top keywords from cluster texts using TF-IDF."""
        try:
            # Combine all texts
            combined_text = " ".join(texts)
            
            # Use TF-IDF to extract keywords
            vectorizer = TfidfVectorizer(
                max_features=top_n,
                stop_words='english',
                ngram_range=(1, 2),
                max_df=0.8,
                min_df=1
            )
            
            tfidf_matrix = vectorizer.fit_transform([combined_text])
            feature_names = vectorizer.get_feature_names_out()
            
            # Get scores
            scores = tfidf_matrix.toarray()[0]
            
            # Sort by score
            keyword_scores = list(zip(feature_names, scores))
            keyword_scores.sort(key=lambda x: x[1], reverse=True)
            
            # Return top keywords
            keywords = [kw for kw, score in keyword_scores[:top_n]]
            
            return keywords
        
        except Exception as e:
            logger.error(f"Error extracting keywords: {e}")
            return []
    
    def _generate_name_from_keywords(self, keywords: List[str]) -> str:
        """Generate a readable cluster name from keywords."""
        if not keywords:
            return "Miscellaneous"
        
        # Take top 2-3 keywords and create a name
        if len(keywords) >= 2:
            # Capitalize and join
            name_parts = [kw.title() for kw in keywords[:2]]
            return " & ".join(name_parts)
        else:
            return keywords[0].title()
    
    def get_cluster_name(self, cluster_id: int) -> str:
        """Get name for a cluster."""
        return self.cluster_names.get(cluster_id, f"Cluster_{cluster_id}")
    
    def get_cluster_summary(self, cluster_id: int) -> str:
        """Get summary for a cluster."""
        return self.cluster_summaries.get(cluster_id, "")
    
    def get_cluster_keywords(self, cluster_id: int) -> List[str]:
        """Get keywords for a cluster."""
        return self.cluster_keywords.get(cluster_id, [])
