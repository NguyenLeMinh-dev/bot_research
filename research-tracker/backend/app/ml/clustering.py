"""
Clustering service using scikit-learn algorithms
Replaces HDBSCAN with pure-Python alternatives that work on Windows without C++ compiler
"""
from sklearn.cluster import DBSCAN, AgglomerativeClustering
from sklearn.preprocessing import StandardScaler
import numpy as np
from typing import List, Dict, Any

class ClusteringService:
    """
    Handles paper clustering using scikit-learn algorithms
    
    Uses DBSCAN for automatic cluster detection (similar to HDBSCAN)
    Falls back to AgglomerativeClustering if needed
    """
    
    def __init__(self, method='dbscan'):
        """
        Initialize clustering service
        
        Args:
            method: 'dbscan' or 'agglomerative'
        """
        self.method = method
        self.scaler = StandardScaler()
    
    def cluster_papers(self, embeddings: np.ndarray, min_cluster_size: int = 5) -> Dict[str, Any]:
        """
        Cluster papers based on their embeddings
        
        Args:
            embeddings: numpy array of paper embeddings (n_papers, embedding_dim)
            min_cluster_size: minimum papers per cluster
            
        Returns:
            Dictionary with cluster labels and statistics
        """
        # Normalize embeddings
        embeddings_scaled = self.scaler.fit_transform(embeddings)
        
        if self.method == 'dbscan':
            # DBSCAN: Automatically finds number of clusters
            # eps: maximum distance between samples in same cluster
            # min_samples: minimum cluster size
            clusterer = DBSCAN(
                eps=0.5,  # Adjust based on your data
                min_samples=min_cluster_size,
                metric='cosine'  # Good for embeddings
            )
            labels = clusterer.fit_predict(embeddings_scaled)
            
        else:  # agglomerative
            # AgglomerativeClustering: Need to specify number of clusters
            # Estimate number of clusters (can be improved)
            n_clusters = max(2, len(embeddings) // 20)  # ~20 papers per cluster
            
            clusterer = AgglomerativeClustering(
                n_clusters=n_clusters,
                metric='cosine',
                linkage='average'
            )
            labels = clusterer.fit_predict(embeddings_scaled)
        
        # Calculate statistics
        unique_labels = set(labels)
        n_clusters = len(unique_labels) - (1 if -1 in unique_labels else 0)
        n_noise = list(labels).count(-1)
        
        # Group papers by cluster
        clusters = {}
        for label in unique_labels:
            if label == -1:
                continue  # Skip noise points
            
            cluster_indices = np.where(labels == label)[0]
            clusters[int(label)] = {
                'size': len(cluster_indices),
                'paper_indices': cluster_indices.tolist()
            }
        
        return {
            'labels': labels.tolist(),
            'n_clusters': n_clusters,
            'n_noise': n_noise,
            'clusters': clusters,
            'method': self.method
        }
    
    def get_cluster_keywords(self, cluster_papers: List[str], top_n: int = 10) -> List[str]:
        """
        Extract top keywords from cluster papers using TF-IDF
        
        Args:
            cluster_papers: List of paper abstracts/titles
            top_n: Number of top keywords to return
            
        Returns:
            List of top keywords
        """
        from sklearn.feature_extraction.text import TfidfVectorizer
        
        # Simple keyword extraction
        vectorizer = TfidfVectorizer(
            max_features=top_n,
            stop_words='english',
            ngram_range=(1, 2)  # Unigrams and bigrams
        )
        
        try:
            tfidf_matrix = vectorizer.fit_transform(cluster_papers)
            keywords = vectorizer.get_feature_names_out()
            return keywords.tolist()
        except:
            return []


# Example usage
if __name__ == "__main__":
    # Test with dummy data
    np.random.seed(42)
    
    # Create 3 clusters of embeddings
    cluster1 = np.random.randn(20, 384) + [1, 0, 0]  # Cluster around [1,0,0]
    cluster2 = np.random.randn(20, 384) + [0, 1, 0]  # Cluster around [0,1,0]
    cluster3 = np.random.randn(20, 384) + [0, 0, 1]  # Cluster around [0,0,1]
    
    embeddings = np.vstack([cluster1, cluster2, cluster3])
    
    # Test clustering
    service = ClusteringService(method='dbscan')
    results = service.cluster_papers(embeddings, min_cluster_size=5)
    
    print(f"Found {results['n_clusters']} clusters")
    print(f"Noise points: {results['n_noise']}")
    print(f"Method: {results['method']}")
    
    for cluster_id, info in results['clusters'].items():
        print(f"Cluster {cluster_id}: {info['size']} papers")
