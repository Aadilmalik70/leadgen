"""
Application Configuration
Centralized settings management using Pydantic
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # API Settings
    app_name: str = "Lead Generation API"
    app_version: str = "1.0.0"
    debug: bool = Field(default=False, env="DEBUG")

    # Supabase Configuration
    supabase_url: str = Field(..., env="SUPABASE_URL")
    supabase_service_key: str = Field(..., env="SUPABASE_SERVICE_KEY")

    # OpenAI Configuration
    openai_api_key: str = Field(..., env="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4o", env="OPENAI_MODEL")
    openai_temperature: float = Field(default=0.7, env="OPENAI_TEMPERATURE")

    # Email Configuration (Zoho)
    zoho_email: Optional[str] = Field(default=None, env="ZOHO_EMAIL")
    zoho_password: Optional[str] = Field(default=None, env="ZOHO_PASSWORD")
    zoho_smtp_server: str = Field(default="smtp.zoho.in", env="ZOHO_SMTP_SERVER")
    zoho_smtp_port: int = Field(default=587, env="ZOHO_SMTP_PORT")
    zoho_imap_server: str = Field(default="imap.zoho.in", env="ZOHO_IMAP_SERVER")
    zoho_imap_port: int = Field(default=993, env="ZOHO_IMAP_PORT")
    from_name: str = Field(default="Your Name", env="FROM_NAME")

    # Processing Configuration
    default_batch_size: int = Field(default=5, env="DEFAULT_BATCH_SIZE")
    default_delay_seconds: int = Field(default=60, env="DEFAULT_DELAY_SECONDS")
    research_timeout: int = Field(default=5, env="RESEARCH_TIMEOUT")
    linkedin_timeout: int = Field(default=8, env="LINKEDIN_TIMEOUT")

    # Rate Limiting
    max_emails_per_batch: int = Field(default=10, env="MAX_EMAILS_PER_BATCH")

    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
