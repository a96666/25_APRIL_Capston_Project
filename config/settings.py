from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings configuration"""
    
    # Azure AI Language Configuration
    azure_ai_language_endpoint: str
    azure_ai_language_key: str
    azure_ai_language_location: str = "eastus"
    
    # Azure OpenAI Configuration (Optional)
    azure_openai_endpoint: Optional[str] = None
    azure_openai_key: Optional[str] = None
    azure_openai_api_version: str = "2023-12-01-preview"
    azure_openai_deployment_name: Optional[str] = None
    
    # Database Configuration
    database_url: str = "postgresql+asyncpg://user:password@localhost:5432/chatbot_db"
    redis_url: str = "redis://localhost:6379/0"
    
    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_debug: bool = False
    
    # Security
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # External System Integration
    crm_api_url: Optional[str] = None
    crm_api_key: Optional[str] = None
    ticketing_api_url: Optional[str] = None
    ticketing_api_key: Optional[str] = None
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "logs/app.log"
    
    # Chatbot Configuration
    max_conversation_length: int = 20
    response_timeout_seconds: int = 30
    confidence_threshold: float = 0.7
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
