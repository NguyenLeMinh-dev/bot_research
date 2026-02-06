"""
Paper Analyzer API Endpoints
Handles paper analysis requests
"""
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel, HttpUrl
from typing import Optional
import traceback

from app.services.paper_analyzer import get_paper_analyzer, AnalysisResult
from app.services.pdf_extractor import extract_text_from_bytes, extract_text_from_url

router = APIRouter()


# --- Request/Response Models ---

class TextAnalyzeRequest(BaseModel):
    """Request to analyze paper from text input"""
    content: str
    title: Optional[str] = None
    analysis_type: str = "full"  # "full", "summary", "keywords"


class UrlAnalyzeRequest(BaseModel):
    """Request to analyze paper from URL"""
    url: str
    title: Optional[str] = None
    analysis_type: str = "full"


class AnalyzeResponse(BaseModel):
    """Analysis response"""
    success: bool
    analysis: Optional[str] = None
    error: Optional[str] = None
    model_used: Optional[str] = None
    tokens_used: int = 0


# --- Endpoints ---

@router.post("/analyze/text", response_model=AnalyzeResponse)
async def analyze_text(request: TextAnalyzeRequest):
    """
    Phân tích paper từ text content (abstract hoặc full text)
    
    - **content**: Nội dung paper (abstract hoặc toàn văn)
    - **title**: Tiêu đề paper (optional)
    - **analysis_type**: "full" | "summary" | "keywords"
    """
    if not request.content.strip():
        raise HTTPException(status_code=400, detail="Content cannot be empty")
    
    if len(request.content) < 100:
        raise HTTPException(
            status_code=400, 
            detail="Content too short. Please provide at least the abstract (100+ characters)"
        )
    
    try:
        analyzer = get_paper_analyzer()
        
        if request.analysis_type == "summary":
            result = await analyzer.get_summary(request.content)
        elif request.analysis_type == "keywords":
            result = await analyzer.get_keywords(request.content)
        else:
            result = await analyzer.analyze_paper(request.content, request.title)
        
        return AnalyzeResponse(
            success=result.success,
            analysis=result.content if result.success else None,
            error=result.error,
            model_used=result.model_used,
            tokens_used=result.tokens_used
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.post("/analyze/url", response_model=AnalyzeResponse)
async def analyze_url(request: UrlAnalyzeRequest):
    """
    Phân tích paper từ URL (PDF link hoặc arXiv)
    
    - **url**: Link đến PDF paper
    - **title**: Tiêu đề paper (optional)
    - **analysis_type**: "full" | "summary" | "keywords"
    """
    try:
        # Extract text from PDF URL
        paper_content = await extract_text_from_url(request.url)
        
        if not paper_content.strip():
            raise HTTPException(
                status_code=400, 
                detail="Could not extract text from PDF. File might be image-based."
            )
        
        # Analyze
        analyzer = get_paper_analyzer()
        
        if request.analysis_type == "summary":
            result = await analyzer.get_summary(paper_content)
        elif request.analysis_type == "keywords":
            result = await analyzer.get_keywords(paper_content)
        else:
            result = await analyzer.analyze_paper(paper_content, request.title)
        
        return AnalyzeResponse(
            success=result.success,
            analysis=result.content if result.success else None,
            error=result.error,
            model_used=result.model_used,
            tokens_used=result.tokens_used
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.post("/analyze/upload", response_model=AnalyzeResponse)
async def analyze_upload(
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    analysis_type: str = Form("full")
):
    """
    Upload và phân tích PDF paper
    
    - **file**: PDF file to upload
    - **title**: Tiêu đề paper (optional)
    - **analysis_type**: "full" | "summary" | "keywords"
    """
    # Validate file type
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported"
        )
    
    # Check file size (max 20MB)
    contents = await file.read()
    if len(contents) > 20 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="File too large. Maximum size is 20MB"
        )
    
    try:
        # Extract text from PDF
        paper_content = extract_text_from_bytes(contents)
        
        if not paper_content.strip():
            raise HTTPException(
                status_code=400,
                detail="Could not extract text from PDF. File might be image-based or corrupted."
            )
        
        # Analyze
        analyzer = get_paper_analyzer()
        
        if analysis_type == "summary":
            result = await analyzer.get_summary(paper_content)
        elif analysis_type == "keywords":
            result = await analyzer.get_keywords(paper_content)
        else:
            result = await analyzer.analyze_paper(paper_content, title)
        
        return AnalyzeResponse(
            success=result.success,
            analysis=result.content if result.success else None,
            error=result.error,
            model_used=result.model_used,
            tokens_used=result.tokens_used
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/health")
async def analyzer_health():
    """Check if analyzer service is configured properly"""
    try:
        from app.core.config import settings
        
        has_api_key = bool(settings.groq_api_key and settings.groq_api_key != "your_groq_api_key_here")
        
        return {
            "status": "ok" if has_api_key else "missing_api_key",
            "model": settings.groq_model,
            "message": "Ready" if has_api_key else "Please set GROQ_API_KEY in .env file"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
