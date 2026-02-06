from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql://user:password@localhost:5432/research_tracker"
    
    # FAISS
    faiss_index_path: str = "data/faiss_index.bin"
    
    # arXiv
    arxiv_rate_limit: int = 3
    arxiv_max_results: int = 100
    
    # Ollama (optional)
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2:3b"
    
    # Groq API (recommended for paper analysis)
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    
    # Semantic Scholar (optional)
    semantic_scholar_api_key: str = ""
    
    # Environment
    environment: str = "development"
    
    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache()
def get_settings():
    return Settings()

settings = get_settings()
