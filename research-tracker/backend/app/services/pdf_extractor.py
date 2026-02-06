"""
PDF Text Extractor
Extracts text content from PDF files or URLs
"""
import io
import httpx
from pathlib import Path
from typing import Optional, Union

# Try to import PyMuPDF (fitz)
try:
    import fitz  # PyMuPDF
    HAS_PYMUPDF = True
except ImportError:
    HAS_PYMUPDF = False
    print("Warning: PyMuPDF not installed. PDF extraction will be limited.")


class PDFExtractor:
    """Extract text from PDF files"""
    
    def __init__(self):
        if not HAS_PYMUPDF:
            raise ImportError(
                "PyMuPDF is required for PDF extraction. "
                "Install with: pip install pymupdf"
            )
    
    def extract_from_file(self, file_path: Union[str, Path]) -> str:
        """
        Extract text from a local PDF file
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Extracted text content
        """
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"PDF file not found: {file_path}")
        
        if not file_path.suffix.lower() == '.pdf':
            raise ValueError(f"Not a PDF file: {file_path}")
        
        return self._extract_text(file_path)
    
    def extract_from_bytes(self, pdf_bytes: bytes) -> str:
        """
        Extract text from PDF bytes (e.g., from file upload)
        
        Args:
            pdf_bytes: PDF file content as bytes
            
        Returns:
            Extracted text content
        """
        return self._extract_text(stream=pdf_bytes)
    
    async def extract_from_url(self, url: str) -> str:
        """
        Download PDF from URL and extract text
        
        Args:
            url: URL to PDF file
            
        Returns:
            Extracted text content
        """
        # Validate URL
        if not url.lower().endswith('.pdf') and 'arxiv.org/pdf' not in url.lower():
            # Try to convert arxiv abstract URL to PDF URL
            if 'arxiv.org/abs/' in url:
                url = url.replace('/abs/', '/pdf/') + '.pdf'
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, follow_redirects=True)
            response.raise_for_status()
            
            if 'application/pdf' not in response.headers.get('content-type', ''):
                # Check if it's still PDF despite wrong content-type
                if not response.content[:4] == b'%PDF':
                    raise ValueError(f"URL does not point to a PDF file: {url}")
            
            return self.extract_from_bytes(response.content)
    
    def _extract_text(
        self, 
        file_path: Optional[Path] = None, 
        stream: Optional[bytes] = None
    ) -> str:
        """
        Internal method to extract text using PyMuPDF
        
        Args:
            file_path: Path to PDF file
            stream: PDF content as bytes
            
        Returns:
            Extracted text
        """
        if file_path:
            doc = fitz.open(file_path)
        elif stream:
            doc = fitz.open(stream=stream, filetype="pdf")
        else:
            raise ValueError("Either file_path or stream must be provided")
        
        text_parts = []
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text("text")
            
            # Clean up the text
            text = self._clean_text(text)
            
            if text.strip():
                text_parts.append(f"--- Page {page_num + 1} ---\n{text}")
        
        doc.close()
        
        full_text = "\n\n".join(text_parts)
        
        # Limit text length for LLM context
        max_chars = 50000  # ~12k tokens
        if len(full_text) > max_chars:
            full_text = full_text[:max_chars] + "\n\n[... Truncated due to length ...]"
        
        return full_text
    
    def _clean_text(self, text: str) -> str:
        """Clean extracted text"""
        # Remove excessive whitespace
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            line = line.strip()
            if line:
                cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)


# Singleton instance
_pdf_extractor: Optional[PDFExtractor] = None

def get_pdf_extractor() -> PDFExtractor:
    """Get or create PDF extractor instance"""
    global _pdf_extractor
    if _pdf_extractor is None:
        _pdf_extractor = PDFExtractor()
    return _pdf_extractor


# Convenience functions
def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from PDF file path"""
    return get_pdf_extractor().extract_from_file(file_path)


def extract_text_from_bytes(pdf_bytes: bytes) -> str:
    """Extract text from PDF bytes"""
    return get_pdf_extractor().extract_from_bytes(pdf_bytes)


async def extract_text_from_url(url: str) -> str:
    """Extract text from PDF URL"""
    return await get_pdf_extractor().extract_from_url(url)
