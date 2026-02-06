"""
Embedding Generator
Creates semantic embeddings for research papers using sentence-transformers
"""
from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Union
import torch

class EmbeddingGenerator:
    """
    Generates embeddings for research papers
    Uses sentence-transformers for semantic encoding
    """
    
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        """
        Initialize embedding generator
        
        Args:
            model_name: Sentence-transformers model name
                       'all-MiniLM-L6-v2' - Fast, 384-dim, good quality (default)
                       'all-mpnet-base-v2' - Slower, 768-dim, better quality
        """
        print(f"Loading embedding model: {model_name}...")
        self.model = SentenceTransformer(model_name)
        self.dimension = self.model.get_sentence_embedding_dimension()
        print(f"✅ Model loaded. Embedding dimension: {self.dimension}")
        
        # Use GPU if available
        if torch.cuda.is_available():
            self.model = self.model.cuda()
            print("✅ Using GPU for embeddings")
        else:
            print("ℹ️  Using CPU for embeddings")
    
    def generate(self, text: str) -> np.ndarray:
        """
        Generate embedding for a single text
        
        Args:
            text: Input text (paper title + abstract)
            
        Returns:
            Embedding vector (384-dim for default model)
        """
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding.astype('float32')
    
    def generate_batch(self, texts: List[str], batch_size: int = 32) -> np.ndarray:
        """
        Generate embeddings for multiple texts (faster)
        
        Args:
            texts: List of input texts
            batch_size: Batch size for encoding
            
        Returns:
            Array of embeddings (n_texts, dimension)
        """
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            convert_to_numpy=True,
            show_progress_bar=True
        )
        return embeddings.astype('float32')
    
    def generate_for_paper(self, title: str, abstract: str) -> np.ndarray:
        """
        Generate embedding for a research paper
        Combines title and abstract for better context
        
        Args:
            title: Paper title
            abstract: Paper abstract
            
        Returns:
            Embedding vector
        """
        # Combine title and abstract with special formatting
        text = f"{title}. {abstract}"
        return self.generate(text)
    
    def generate_for_papers_batch(self, 
                                   titles: List[str], 
                                   abstracts: List[str],
                                   batch_size: int = 32) -> np.ndarray:
        """
        Generate embeddings for multiple papers (efficient)
        
        Args:
            titles: List of paper titles
            abstracts: List of paper abstracts
            batch_size: Batch size for encoding
            
        Returns:
            Array of embeddings (n_papers, dimension)
        """
        # Combine titles and abstracts
        texts = [f"{title}. {abstract}" 
                for title, abstract in zip(titles, abstracts)]
        
        return self.generate_batch(texts, batch_size)
    
    def similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """
        Compute cosine similarity between two embeddings
        
        Args:
            embedding1: First embedding
            embedding2: Second embedding
            
        Returns:
            Similarity score (0-1, higher is more similar)
        """
        # Normalize
        emb1_norm = embedding1 / np.linalg.norm(embedding1)
        emb2_norm = embedding2 / np.linalg.norm(embedding2)
        
        # Cosine similarity
        similarity = np.dot(emb1_norm, emb2_norm)
        return float(similarity)


# Singleton instance for reuse
_embedding_generator = None

def get_embedding_generator() -> EmbeddingGenerator:
    """Get or create singleton embedding generator"""
    global _embedding_generator
    if _embedding_generator is None:
        _embedding_generator = EmbeddingGenerator()
    return _embedding_generator


# Example usage
if __name__ == "__main__":
    # Create generator
    generator = EmbeddingGenerator()
    
    # Test with sample paper
    title = "BEVFormer: Learning Bird's-Eye-View Representation from Multi-Camera Images"
    abstract = "We propose BEVFormer, a novel framework for bird's-eye-view (BEV) perception..."
    
    print("\nGenerating embedding for sample paper...")
    embedding = generator.generate_for_paper(title, abstract)
    
    print(f"Embedding shape: {embedding.shape}")
    print(f"Embedding dtype: {embedding.dtype}")
    print(f"First 5 values: {embedding[:5]}")
    
    # Test batch generation
    print("\nTesting batch generation...")
    titles = [
        "LiDAR-based 3D Object Detection",
        "Radar Point Cloud Processing",
        "Camera-based Depth Estimation"
    ]
    abstracts = [
        "We propose a method for 3D object detection using LiDAR point clouds...",
        "This paper presents a novel approach for processing radar point clouds...",
        "We introduce a deep learning method for monocular depth estimation..."
    ]
    
    embeddings = generator.generate_for_papers_batch(titles, abstracts)
    print(f"Batch embeddings shape: {embeddings.shape}")
    
    # Test similarity
    sim = generator.similarity(embeddings[0], embeddings[1])
    print(f"\nSimilarity between paper 1 and 2: {sim:.4f}")
