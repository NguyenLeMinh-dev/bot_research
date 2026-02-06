"""
Paper API endpoints
Handles paper retrieval, search, and management
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
from app.core.database import get_db
from app.models.paper import Paper
from pydantic import BaseModel
import uuid

router = APIRouter()

# Pydantic models for request/response
class PaperResponse(BaseModel):
    id: uuid.UUID  # Changed from str to UUID
    arxiv_id: Optional[str]
    title: str
    abstract: str
    authors: List[str]
    date_published: datetime
    source: str
    sensor_types: List[str]
    keywords: Optional[List[str]]
    pdf_url: Optional[str]
    citation_count: int
    
    class Config:
        from_attributes = True

class PaperListResponse(BaseModel):
    total: int
    papers: List[PaperResponse]
    page: int
    page_size: int

@router.get("/", response_model=PaperListResponse)
def list_papers(
    skip: int = Query(0, ge=0, description="Number of papers to skip"),
    limit: int = Query(20, ge=1, le=100, description="Number of papers to return"),
    sensor_type: Optional[str] = Query(None, description="Filter by sensor type"),
    source: Optional[str] = Query(None, description="Filter by source (arxiv, cvpr, etc)"),
    days_back: Optional[int] = Query(None, ge=1, description="Papers from last N days"),
    db: Session = Depends(get_db)
):
    """
    List papers with optional filtering
    
    - **skip**: Pagination offset
    - **limit**: Number of results (max 100)
    - **sensor_type**: Filter by LiDAR, Radar, Camera, Fusion
    - **source**: Filter by arxiv, cvpr, etc
    - **days_back**: Only papers from last N days
    """
    query = db.query(Paper)
    
    # Apply filters
    if sensor_type:
        query = query.filter(Paper.sensor_types.any(sensor_type))
    
    if source:
        query = query.filter(Paper.source == source)
    
    if days_back:
        cutoff_date = datetime.utcnow() - timedelta(days=days_back)
        query = query.filter(Paper.date_published >= cutoff_date)
    
    # Get total count
    total = query.count()
    
    # Get papers
    papers = query.order_by(Paper.date_published.desc()).offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "papers": papers,
        "page": skip // limit + 1,
        "page_size": limit
    }

@router.get("/{paper_id}", response_model=PaperResponse)
def get_paper(paper_id: str, db: Session = Depends(get_db)):
    """
    Get a specific paper by ID
    
    - **paper_id**: UUID of the paper
    """
    try:
        paper_uuid = uuid.UUID(paper_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid paper ID format")
    
    paper = db.query(Paper).filter(Paper.id == paper_uuid).first()
    
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    
    return paper

@router.get("/arxiv/{arxiv_id}", response_model=PaperResponse)
def get_paper_by_arxiv_id(arxiv_id: str, db: Session = Depends(get_db)):
    """
    Get a paper by arXiv ID
    
    - **arxiv_id**: arXiv identifier (e.g., 2203.17270)
    """
    paper = db.query(Paper).filter(Paper.arxiv_id == arxiv_id).first()
    
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    
    return paper

@router.get("/stats/summary")
def get_stats(db: Session = Depends(get_db)):
    """
    Get database statistics
    
    Returns counts by sensor type, source, and recent activity
    """
    total_papers = db.query(Paper).count()
    
    # Count by sensor type
    sensor_counts = {}
    for sensor in ["LiDAR", "Radar", "Camera", "Fusion"]:
        count = db.query(Paper).filter(
            Paper.sensor_types.any(sensor)
        ).count()
        sensor_counts[sensor] = count
    
    # Count by source
    sources = db.query(Paper.source).distinct().all()
    source_counts = {}
    for (source,) in sources:
        count = db.query(Paper).filter(Paper.source == source).count()
        source_counts[source] = count
    
    # Recent papers (last 7 days)
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_count = db.query(Paper).filter(
        Paper.date_published >= week_ago
    ).count()
    
    return {
        "total_papers": total_papers,
        "by_sensor_type": sensor_counts,
        "by_source": source_counts,
        "recent_papers_7d": recent_count
    }
