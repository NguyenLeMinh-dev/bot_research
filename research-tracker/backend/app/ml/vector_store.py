"""
FAISS Vector Store
Manages paper embeddings for semantic search
"""
import faiss
import numpy as np
import pickle
from pathlib import Path
from typing import List, Tuple, Optional, Dict
import os

class VectorStore:
    """
    FAISS-based vector store for paper embeddings
    Provides fast similarity search for semantic paper retrieval
    """
    
    def __init__(self, dimension: int = 384, index_path: Optional[str] = None):
        """
        Initialize vector store
        
        Args:
            dimension: Embedding dimension (384 for all-MiniLM-L6-v2)
            index_path: Path to save/load index (default: data/faiss_index.bin)
        """
        self.dimension = dimension
        self.index_path = index_path or "data/faiss_index.bin"
        self.map_path = self.index_path + ".map"
        
        # Initialize FAISS index (L2 distance for cosine similarity after normalization)
        self.index = faiss.IndexFlatL2(dimension)
        
        # Map FAISS index position to paper_id
        self.id_map = {}  # {faiss_idx: paper_id}
        self.reverse_map = {}  # {paper_id: faiss_idx}
        
        # Try to load existing index
        if os.path.exists(self.index_path):
            self.load()
    
    def add(self, paper_id: str, embedding: np.ndarray) -> int:
        """
        Add a single embedding to the index
        
        Args:
            paper_id: Unique paper identifier (UUID)
            embedding: Paper embedding vector (384-dim)
            
        Returns:
            FAISS index position
        """
        # Ensure embedding is float32 and 2D
        if embedding.dtype != np.float32:
            embedding = embedding.astype('float32')
        
        if len(embedding.shape) == 1:
            embedding = embedding.reshape(1, -1)
        
        # Normalize for cosine similarity
        faiss.normalize_L2(embedding)
        
        # Get current index position
        idx = self.index.ntotal
        
        # Add to FAISS index
        self.index.add(embedding)
        
        # Update mappings
        self.id_map[idx] = str(paper_id)
        self.reverse_map[str(paper_id)] = idx
        
        return idx
    
    def add_batch(self, paper_ids: List[str], embeddings: np.ndarray) -> List[int]:
        """
        Add multiple embeddings at once (faster)
        
        Args:
            paper_ids: List of paper IDs
            embeddings: Array of embeddings (n_papers, dimension)
            
        Returns:
            List of FAISS index positions
        """
        # Ensure correct dtype
        if embeddings.dtype != np.float32:
            embeddings = embeddings.astype('float32')
        
        # Normalize for cosine similarity
        faiss.normalize_L2(embeddings)
        
        # Get starting index
        start_idx = self.index.ntotal
        
        # Add to FAISS
        self.index.add(embeddings)
        
        # Update mappings
        indices = []
        for i, paper_id in enumerate(paper_ids):
            idx = start_idx + i
            self.id_map[idx] = str(paper_id)
            self.reverse_map[str(paper_id)] = idx
            indices.append(idx)
        
        return indices
    
    def search(self, query_embedding: np.ndarray, top_k: int = 10) -> List[Tuple[str, float]]:
        """
        Search for similar papers
        
        Args:
            query_embedding: Query vector (384-dim)
            top_k: Number of results to return
            
        Returns:
            List of (paper_id, distance) tuples, sorted by similarity
        """
        if self.index.ntotal == 0:
            return []
        
        # Ensure correct format
        if query_embedding.dtype != np.float32:
            query_embedding = query_embedding.astype('float32')
        
        if len(query_embedding.shape) == 1:
            query_embedding = query_embedding.reshape(1, -1)
        
        # Normalize
        faiss.normalize_L2(query_embedding)
        
        # Search
        k = min(top_k, self.index.ntotal)
        distances, indices = self.index.search(query_embedding, k)
        
        # Convert to (paper_id, distance) tuples
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx in self.id_map:
                paper_id = self.id_map[idx]
                # Convert L2 distance to similarity score (0-1, higher is better)
                similarity = 1.0 / (1.0 + dist)
                results.append((paper_id, float(similarity)))
        
        return results
    
    def get_embedding(self, paper_id: str) -> Optional[np.ndarray]:
        """
        Retrieve embedding for a paper
        
        Args:
            paper_id: Paper ID
            
        Returns:
            Embedding vector or None if not found
        """
        if str(paper_id) not in self.reverse_map:
            return None
        
        idx = self.reverse_map[str(paper_id)]
        embedding = self.index.reconstruct(int(idx))
        return embedding
    
    def remove(self, paper_id: str) -> bool:
        """
        Remove a paper from the index
        Note: FAISS doesn't support efficient removal, so we just remove from mapping
        
        Args:
            paper_id: Paper ID to remove
            
        Returns:
            True if removed, False if not found
        """
        if str(paper_id) not in self.reverse_map:
            return False
        
        idx = self.reverse_map[str(paper_id)]
        del self.id_map[idx]
        del self.reverse_map[str(paper_id)]
        return True
    
    def save(self, path: Optional[str] = None) -> None:
        """
        Save index and mappings to disk
        
        Args:
            path: Path to save (default: self.index_path)
        """
        save_path = path or self.index_path
        
        # Create directory if needed
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Save FAISS index
        faiss.write_index(self.index, save_path)
        
        # Save mappings
        with open(self.map_path, 'wb') as f:
            pickle.dump({
                'id_map': self.id_map,
                'reverse_map': self.reverse_map
            }, f)
        
        print(f"✅ Vector store saved to {save_path}")
        print(f"   Total vectors: {self.index.ntotal}")
    
    def load(self, path: Optional[str] = None) -> None:
        """
        Load index and mappings from disk
        
        Args:
            path: Path to load from (default: self.index_path)
        """
        load_path = path or self.index_path
        
        if not os.path.exists(load_path):
            print(f"⚠️  Index file not found: {load_path}")
            return
        
        # Load FAISS index
        self.index = faiss.read_index(load_path)
        
        # Load mappings
        if os.path.exists(self.map_path):
            with open(self.map_path, 'rb') as f:
                data = pickle.load(f)
                self.id_map = data['id_map']
                self.reverse_map = data['reverse_map']
        
        print(f"✅ Vector store loaded from {load_path}")
        print(f"   Total vectors: {self.index.ntotal}")
    
    def clear(self) -> None:
        """Clear all vectors from the index"""
        self.index = faiss.IndexFlatL2(self.dimension)
        self.id_map = {}
        self.reverse_map = {}
    
    def stats(self) -> Dict:
        """Get statistics about the vector store"""
        return {
            'total_vectors': self.index.ntotal,
            'dimension': self.dimension,
            'index_path': self.index_path,
            'is_trained': self.index.is_trained
        }


# Example usage
if __name__ == "__main__":
    # Create vector store
    store = VectorStore(dimension=384)
    
    # Add some dummy embeddings
    print("Adding test embeddings...")
    for i in range(10):
        paper_id = f"paper_{i}"
        embedding = np.random.randn(384).astype('float32')
        store.add(paper_id, embedding)
    
    # Search
    print("\nSearching...")
    query = np.random.randn(384).astype('float32')
    results = store.search(query, top_k=5)
    
    print(f"Top 5 results:")
    for paper_id, score in results:
        print(f"  {paper_id}: {score:.4f}")
    
    # Save
    print("\nSaving...")
    store.save()
    
    # Stats
    print("\nStats:")
    print(store.stats())
