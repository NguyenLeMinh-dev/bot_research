"""
Discovery Service for Research Tracker
Handles async crawling of papers from arXiv with bulk upsert optimization
"""
import asyncio
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
import arxiv
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.core.database import SessionLocal
from app.models.paper import Paper


@dataclass
class DiscoveryJob:
    """Represents a discovery crawl job"""
    job_id: str
    query: str
    limit: int
    status: str = "pending"  # pending, running, completed, failed
    progress: int = 0  # 0-100
    papers_found: int = 0
    papers_saved: int = 0
    error: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    results: List[Dict[str, Any]] = field(default_factory=list)


# In-memory job storage (for simplicity; can be replaced with Redis)
_jobs: Dict[str, DiscoveryJob] = {}


def get_job(job_id: str) -> Optional[DiscoveryJob]:
    """Get a job by ID"""
    return _jobs.get(job_id)


def list_jobs() -> List[DiscoveryJob]:
    """List all jobs"""
    return list(_jobs.values())


def create_job(query: str, limit: int = 100) -> DiscoveryJob:
    """Create a new discovery job"""
    job_id = str(uuid.uuid4())[:8]  # Short ID for convenience
    job = DiscoveryJob(
        job_id=job_id,
        query=query,
        limit=limit,
        status="pending",
        started_at=datetime.utcnow()
    )
    _jobs[job_id] = job
    return job


async def run_discovery(job_id: str):
    """
    Execute the discovery crawl asynchronously
    This is the main worker function that runs in the background
    """
    job = get_job(job_id)
    if not job:
        return
    
    job.status = "running"
    job.started_at = datetime.utcnow()
    
    try:
        # Build arXiv search query
        # Searching in title, abstract, and categories
        search = arxiv.Search(
            query=job.query,
            max_results=job.limit,
            sort_by=arxiv.SortCriterion.SubmittedDate,
            sort_order=arxiv.SortOrder.Descending
        )
        
        papers_data = []
        batch_size = 10  # Update progress every 10 papers
        
        # Fetch papers from arXiv
        client = arxiv.Client()
        results = list(client.results(search))
        job.papers_found = len(results)
        
        for i, result in enumerate(results):
            # Extract paper metadata
            paper_data = {
                "arxiv_id": result.entry_id.split("/")[-1],
                "title": result.title,
                "abstract": result.summary,
                "authors": [author.name for author in result.authors],
                "date_published": result.published,
                "date_updated": result.updated,
                "source": "arxiv",
                "categories": list(result.categories),
                "sensor_types": _detect_sensor_types(result.title + " " + result.summary),
                "keywords": _extract_keywords(result.title + " " + result.summary),
                "pdf_url": result.pdf_url,
                "citation_count": 0,
            }
            papers_data.append(paper_data)
            
            # Update progress
            job.progress = int((i + 1) / job.limit * 100)
            
            # Small delay to not overwhelm arXiv API
            if (i + 1) % batch_size == 0:
                await asyncio.sleep(0.1)
        
        # Bulk upsert to database
        job.papers_saved = await _bulk_upsert_papers(papers_data)
        job.results = papers_data[:10]  # Store first 10 for quick preview
        
        job.status = "completed"
        job.progress = 100
        job.completed_at = datetime.utcnow()
        
    except Exception as e:
        job.status = "failed"
        job.error = str(e)
        job.completed_at = datetime.utcnow()


async def _bulk_upsert_papers(papers_data: List[Dict]) -> int:
    """
    Bulk upsert papers to database using PostgreSQL ON CONFLICT
    Returns number of papers actually inserted (not counting conflicts)
    """
    if not papers_data:
        return 0
    
    db: Session = SessionLocal()
    try:
        # Prepare insert statement with ON CONFLICT DO NOTHING
        stmt = pg_insert(Paper).values(papers_data)
        stmt = stmt.on_conflict_do_nothing(index_elements=['arxiv_id'])
        
        result = db.execute(stmt)
        db.commit()
        
        return result.rowcount if result.rowcount else len(papers_data)
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


def _detect_sensor_types(text: str) -> List[str]:
    """Detect sensor types mentioned in text"""
    text_lower = text.lower()
    sensors = []
    
    sensor_keywords = {
        "LiDAR": ["lidar", "point cloud", "3d scanning", "laser scanning"],
        "Radar": ["radar", "millimeter wave", "mmwave", "fmcw"],
        "Camera": ["camera", "image", "visual", "rgb", "monocular", "stereo"],
        "Fusion": ["sensor fusion", "multi-modal", "multimodal", "cross-modal"]
    }
    
    for sensor, keywords in sensor_keywords.items():
        if any(kw in text_lower for kw in keywords):
            sensors.append(sensor)
    
    return sensors if sensors else ["Other"]


def _extract_keywords(text: str) -> List[str]:
    """Extract relevant keywords from text"""
    text_lower = text.lower()
    keywords = []
    
    # Common AI/ML keywords to detect
    keyword_list = [
        "transformer", "attention", "cnn", "neural network", "deep learning",
        "object detection", "segmentation", "classification", "tracking",
        "autonomous driving", "robotics", "vlm", "vla", "llm",
        "bird's eye view", "bev", "3d detection", "perception",
        "slam", "localization", "mapping", "navigation",
        "reinforcement learning", "self-supervised", "contrastive learning"
    ]
    
    for kw in keyword_list:
        if kw in text_lower:
            keywords.append(kw.upper() if len(kw) <= 4 else kw.title())
    
    return keywords[:12]  # Limit to 12 keywords
