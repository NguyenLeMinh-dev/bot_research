from sqlalchemy import Column, String, Text, Integer, DateTime, ARRAY
from sqlalchemy.dialects.postgresql import UUID, JSONB
from datetime import datetime
import uuid
from app.core.database import Base

class Paper(Base):
    __tablename__ = "papers"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    arxiv_id = Column(String(50), unique=True, index=True)
    title = Column(Text, nullable=False)
    abstract = Column(Text, nullable=False)
    authors = Column(JSONB, nullable=False)  # List of author names
    date_published = Column(DateTime, nullable=False, index=True)
    date_updated = Column(DateTime)
    source = Column(String(50), nullable=False)  # 'arxiv', 'cvpr', etc.
    categories = Column(ARRAY(String))  # arXiv categories
    sensor_types = Column(ARRAY(String), index=True)  # ['LiDAR', 'Radar', etc.]
    keywords = Column(ARRAY(String))  # Extracted keywords
    pdf_url = Column(Text)
    citation_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Paper(id={self.id}, title='{self.title[:50]}...')>"
