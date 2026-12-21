from pydantic_settings import BaseSettings
from typing import List, Optional
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # API Settings
    APP_NAME: str = "PrepPilot AI"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"
    
    # Database
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/interview_db"
    
    # LLM Provider Configuration
    LLM_PROVIDER: str = "azure"  # Options: "groq", "openai", "azure"
    
    # Groq LLM
    GROQ_API_KEY: Optional[str] = None
    GROQ_MODEL: str = "llama-3.1-8b-instant"
    
    # OpenAI
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o-mini"  # Options: "gpt-4o", "gpt-4o-mini", "gpt-3.5-turbo"
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    
    # Azure OpenAI (EPAM DIAL)
    AZURE_OPENAI_API_KEY: Optional[str] = None
    AZURE_OPENAI_ENDPOINT: str = "https://ai-proxy.lab.epam.com"
    AZURE_OPENAI_API_VERSION: str = "2024-02-01"
    AZURE_OPENAI_MODEL: str = "gpt-4o-mini-2024-07-18"
    
    # Qdrant Vector DB
    QDRANT_HOST: str = "localhost"
    QDRANT_PORT: int = 6333
    QDRANT_URL: Optional[str] = None
    QDRANT_API_KEY: Optional[str] = None
    QDRANT_COLLECTION: str = "interview_questions"
    
    # Redis (for caching/sessions)
    REDIS_URL: str = "redis://localhost:6379"
    
    # Interview Settings
    MAX_QUESTIONS_PER_SESSION: int = 10
    DEFAULT_EXPERIENCE_LEVEL: str = "mid"
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"  # Ignore extra env variables


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


# Global settings instance
settings = get_settings()
