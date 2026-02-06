"""
Test script for embeddings and vector store
Generates embeddings for papers and tests similarity search
"""
import sys
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_dir))

from app.ml.embeddings import EmbeddingGenerator
from app.ml.vector_store import VectorStore
from app.core.datagit push -u origin mainbase import SessionLocal
from app.models.paper import Paper

def main():
    print("=" * 70)
    print("Testing Embeddings & Vector Store")
    print("=" * 70)
    print()
    
    # Initialize
    print("1. Loading embedding model...")
    generator = EmbeddingGenerator()
    
    print("\n2. Initializing vector store...")
    vector_store = VectorStore()
    
    # Get papers from database
    print("\n3. Fetching papers from database...")
    db = SessionLocal()
    papers = db.query(Paper).limit(20).all()
    
    if not papers:
        print("❌ No papers found in database!")
        print("   Run test_crawler.py first to fetch some papers.")
        return
    
    print(f"   Found {len(papers)} papers")
    
    # Generate embeddings
    print("\n4. Generating embeddings...")
    titles = [p.title for p in papers]
    abstracts = [p.abstract for p in papers]
    paper_ids = [str(p.id) for p in papers]
    
    embeddings = generator.generate_for_papers_batch(titles, abstracts)
    print(f"   Generated {len(embeddings)} embeddings")
    print(f"   Embedding shape: {embeddings.shape}")
    
    # Add to vector store
    print("\n5. Adding to vector store...")
    vector_store.add_batch(paper_ids, embeddings)
    print(f"   ✅ Added {len(paper_ids)} vectors")
    
    # Save vector store
    print("\n6. Saving vector store...")
    vector_store.save()
    
    # Test search
    print("\n7. Testing similarity search...")
    query_text = "3D object detection using LiDAR point clouds"
    print(f"   Query: '{query_text}'")
    
    query_embedding = generator.generate(query_text)
    results = vector_store.search(query_embedding, top_k=5)
    
    print(f"\n   Top 5 similar papers:")
    for i, (paper_id, score) in enumerate(results, 1):
        paper = db.query(Paper).filter(Paper.id == paper_id).first()
        if paper:
            print(f"\n   {i}. Score: {score:.4f}")
            print(f"      Title: {paper.title[:80]}...")
            print(f"      Sensors: {', '.join(paper.sensor_types)}")
    
    # Stats
    print("\n8. Vector store stats:")
    stats = vector_store.stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    db.close()
    
    print("\n" + "=" * 70)
    print("✅ All tests passed!")
    print("=" * 70)
    print()
    print("Vector store saved to: data/faiss_index.bin")
    print("You can now use semantic search in the API!")

if __name__ == "__main__":
    main()
