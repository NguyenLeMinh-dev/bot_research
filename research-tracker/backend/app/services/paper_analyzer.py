"""
Paper Analyzer Service
Uses Groq API to analyze scientific papers
"""
import httpx
from typing import Optional, Dict, Any
from dataclasses import dataclass
from app.core.config import settings
from app.services.prompts import SYSTEM_PROMPT, ANALYSIS_PROMPT, SUMMARY_ONLY_PROMPT, KEYWORDS_ONLY_PROMPT


@dataclass
class AnalysisResult:
    """Result of paper analysis"""
    success: bool
    content: str
    error: Optional[str] = None
    model_used: str = ""
    tokens_used: int = 0


class PaperAnalyzer:
    """
    AI Research Agent for analyzing scientific papers
    Uses Groq API with Llama 3.3 70B model
    """
    
    GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
    
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """
        Initialize Paper Analyzer
        
        Args:
            api_key: Groq API key (defaults to settings)
            model: Model to use (defaults to settings)
        """
        self.api_key = api_key or settings.groq_api_key
        self.model = model or settings.groq_model
        
        if not self.api_key:
            raise ValueError(
                "Groq API key is required. Set GROQ_API_KEY in .env file. "
                "Get your free key at: https://console.groq.com/keys"
            )
    
    async def analyze_paper(
        self, 
        paper_content: str,
        title: Optional[str] = None
    ) -> AnalysisResult:
        """
        Perform full analysis of a scientific paper
        
        Args:
            paper_content: Text content of the paper (abstract or full text)
            title: Optional paper title for context
            
        Returns:
            AnalysisResult with comprehensive analysis
        """
        if title:
            content = f"Tiêu đề: {title}\n\n{paper_content}"
        else:
            content = paper_content
        
        # Prepare prompt
        user_prompt = ANALYSIS_PROMPT.format(paper_content=content)
        
        return await self._call_groq(user_prompt)
    
    async def get_summary(self, paper_content: str) -> AnalysisResult:
        """Get quick summary (5-7 bullet points)"""
        user_prompt = SUMMARY_ONLY_PROMPT.format(paper_content=paper_content)
        return await self._call_groq(user_prompt)
    
    async def get_keywords(self, paper_content: str) -> AnalysisResult:
        """Extract keywords from paper"""
        user_prompt = KEYWORDS_ONLY_PROMPT.format(paper_content=paper_content)
        return await self._call_groq(user_prompt)
    
    async def _call_groq(self, user_prompt: str) -> AnalysisResult:
        """
        Make API call to Groq
        
        Args:
            user_prompt: The user message to send
            
        Returns:
            AnalysisResult
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.3,  # Lower for more consistent analysis
            "max_tokens": 4096,
            "top_p": 0.9
        }
        
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    self.GROQ_API_URL,
                    headers=headers,
                    json=payload
                )
                
                if response.status_code == 401:
                    return AnalysisResult(
                        success=False,
                        content="",
                        error="Invalid API key. Check your GROQ_API_KEY in .env"
                    )
                
                if response.status_code == 429:
                    return AnalysisResult(
                        success=False,
                        content="",
                        error="Rate limit exceeded. Please wait a moment and try again."
                    )
                
                response.raise_for_status()
                data = response.json()
                
                content = data["choices"][0]["message"]["content"]
                usage = data.get("usage", {})
                
                return AnalysisResult(
                    success=True,
                    content=content,
                    model_used=self.model,
                    tokens_used=usage.get("total_tokens", 0)
                )
                
        except httpx.TimeoutException:
            return AnalysisResult(
                success=False,
                content="",
                error="Request timed out. Paper might be too long. Try with abstract only."
            )
        except httpx.HTTPStatusError as e:
            return AnalysisResult(
                success=False,
                content="",
                error=f"API error: {e.response.status_code} - {e.response.text}"
            )
        except Exception as e:
            return AnalysisResult(
                success=False,
                content="",
                error=f"Unexpected error: {str(e)}"
            )


# Singleton instance
_paper_analyzer: Optional[PaperAnalyzer] = None

def get_paper_analyzer() -> PaperAnalyzer:
    """Get or create Paper Analyzer instance"""
    global _paper_analyzer
    if _paper_analyzer is None:
        _paper_analyzer = PaperAnalyzer()
    return _paper_analyzer
