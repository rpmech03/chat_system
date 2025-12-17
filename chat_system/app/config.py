"""Application configuration settings."""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database settings
    database_url: str = "sqlite:///./chat_system.db"
    
    # Vector store settings
    vector_store_path: str = "./vectorstore/faiss_index"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # LLAMA settings
    ollama_base_url: str = "http://localhost:11434"
    llama_model: str = "llama2"
    
    # Application settings
    app_name: str = "Chat System API"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # PDF data source
    pdf_data_path: Optional[str] = None
    
    class Config:
        """Pydantic config."""
        env_file = ".env"
        case_sensitive = False


settings = Settings()

