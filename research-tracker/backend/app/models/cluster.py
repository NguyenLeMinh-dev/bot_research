from sqlalchemy import Column, String, Text, Integer, Date, ARRAY, Boolean, Float
from sqlalchemy.dialects.postgresql import UUID
from datetime import date
import uuid
from app.core.database import Base

class Cluster(Base):
    __tablename__ = "clusters"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    label = Column(Text, nullable=False)
    description = Column(Text)
    week_start = Column(Date, nullable=False, index=True)
    paper_count = Column(Integer, nullable=False)
    keywords = Column(ARRAY(String))
    representative_papers = Column(ARRAY(UUID(as_uuid=True)))  # Paper IDs
    created_at = Column(Date, default=date.today)
    
    def __repr__(self):
        return f"<Cluster(id={self.id}, label='{self.label}')>"


class Trend(Base):
    __tablename__ = "trends"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    cluster_id = Column(UUID(as_uuid=True), index=True)
    week_start = Column(Date, nullable=False, index=True)
    growth_rate = Column(Float)  # Percentage growth
    velocity = Column(Float)  # Papers per day
    interpretation = Column(Text)  # LLM-generated explanation
    is_emerging = Column(Boolean, default=False)
    created_at = Column(Date, default=date.today)
    
    def __repr__(self):
        return f"<Trend(id={self.id}, cluster_id={self.cluster_id}, growth={self.growth_rate})>"
