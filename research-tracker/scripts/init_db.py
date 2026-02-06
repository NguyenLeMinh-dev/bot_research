"""
Database initialization script
Creates all tables in the PostgreSQL database
"""
import sys
from pathlib import Path

# Add backend directory to Python path
backend_dir = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_dir))

from app.core.database import engine, Base
from app.models import Paper, Cluster, Trend

def init_db():
    """Create all database tables"""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created successfully!")
    print("\nTables created:")
    print("  - papers")
    print("  - clusters")
    print("  - trends")

if __name__ == "__main__":
    init_db()
