"""
Discovery API Endpoints
Handles paper discovery requests with background crawling
"""
from fastapi import APIRouter, BackgroundTasks, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

from app.services.discovery_service import (
    create_job, get_job, list_jobs, run_discovery, DiscoveryJob
)

router = APIRouter()


# --- Request/Response Models ---

class DiscoverRequest(BaseModel):
    """Request to start a discovery crawl"""
    query: str
    limit: int = 100  # Default to 100 papers


class DiscoverResponse(BaseModel):
    """Response after starting a discovery job"""
    job_id: str
    message: str
    status: str


class JobStatusResponse(BaseModel):
    """Response for job status check"""
    job_id: str
    query: str
    status: str
    progress: int
    papers_found: int
    papers_saved: int
    error: Optional[str] = None
    preview: List[Dict[str, Any]] = []


class JobListResponse(BaseModel):
    """Response for listing all jobs"""
    total: int
    jobs: List[Dict[str, Any]]


# --- Endpoints ---

@router.post("/discover", response_model=DiscoverResponse)
async def start_discovery(
    request: DiscoverRequest,
    background_tasks: BackgroundTasks
):
    """
    Bắt đầu quét tìm kiếm nghiên cứu mới từ arXiv
    
    - **query**: Từ khóa tìm kiếm (VD: "VLM", "LiDAR object detection")
    - **limit**: Số lượng bài tối đa (mặc định 100)
    
    Trả về job_id để theo dõi tiến độ
    """
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    if request.limit < 1 or request.limit > 500:
        raise HTTPException(status_code=400, detail="Limit must be between 1 and 500")
    
    # Create job and start background task
    job = create_job(query=request.query.strip(), limit=request.limit)
    background_tasks.add_task(run_discovery, job.job_id)
    
    return DiscoverResponse(
        job_id=job.job_id,
        message=f"Discovery started for '{request.query}'. Fetching up to {request.limit} papers.",
        status="running"
    )


@router.get("/status/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str):
    """
    Kiểm tra tiến độ của một job crawl
    
    - **job_id**: ID của job (nhận được từ /discover)
    
    Trả về % tiến độ và số lượng bài đã tìm thấy
    """
    job = get_job(job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail=f"Job '{job_id}' not found")
    
    # Build preview from results
    preview = []
    if job.results:
        for paper in job.results[:5]:  # Show first 5 papers
            preview.append({
                "title": paper.get("title", ""),
                "arxiv_id": paper.get("arxiv_id", ""),
                "date_published": str(paper.get("date_published", "")),
                "sensor_types": paper.get("sensor_types", [])
            })
    
    return JobStatusResponse(
        job_id=job.job_id,
        query=job.query,
        status=job.status,
        progress=job.progress,
        papers_found=job.papers_found,
        papers_saved=job.papers_saved,
        error=job.error,
        preview=preview
    )


@router.get("/jobs", response_model=JobListResponse)
async def list_all_jobs(
    limit: int = Query(10, ge=1, le=50, description="Number of jobs to return")
):
    """
    Liệt kê tất cả các job đã tạo
    
    - **limit**: Số lượng job hiển thị (mặc định 10)
    """
    jobs = list_jobs()
    
    # Sort by most recent first
    jobs_sorted = sorted(
        jobs, 
        key=lambda x: x.started_at if x.started_at else "", 
        reverse=True
    )[:limit]
    
    jobs_data = []
    for job in jobs_sorted:
        jobs_data.append({
            "job_id": job.job_id,
            "query": job.query,
            "status": job.status,
            "progress": job.progress,
            "papers_found": job.papers_found,
            "started_at": str(job.started_at) if job.started_at else None
        })
    
    return JobListResponse(
        total=len(jobs_data),
        jobs=jobs_data
    )


@router.delete("/jobs/{job_id}")
async def cancel_job(job_id: str):
    """
    Hủy một job đang chạy (nếu có thể)
    
    - **job_id**: ID của job cần hủy
    """
    job = get_job(job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail=f"Job '{job_id}' not found")
    
    if job.status == "completed":
        raise HTTPException(status_code=400, detail="Job already completed")
    
    if job.status == "failed":
        raise HTTPException(status_code=400, detail="Job already failed")
    
    # Mark as cancelled (actual cancellation would require more complex async handling)
    job.status = "cancelled"
    job.error = "Job cancelled by user"
    
    return {"message": f"Job '{job_id}' has been cancelled"}
