"""
FastAPI Dependencies
Dependency injection for database clients, LLM clients, and services
"""

from functools import lru_cache
from supabase import create_client, Client
from langchain_openai import ChatOpenAI
from app.config import settings


@lru_cache()
def get_settings():
    """Get cached settings instance"""
    return settings


def get_supabase_client() -> Client:
    """
    Get Supabase client instance

    Returns:
        Supabase Client instance
    """
    return create_client(settings.supabase_url, settings.supabase_service_key)


def get_llm_client() -> ChatOpenAI:
    """
    Get OpenAI/LangChain LLM client

    Returns:
        ChatOpenAI instance configured for JSON responses
    """
    return ChatOpenAI(
        model=settings.openai_model,
        temperature=settings.openai_temperature,
        openai_api_key=settings.openai_api_key,
        model_kwargs={"response_format": {"type": "json_object"}}
    )


class EmailCredentials:
    """Email credentials and configuration"""
    def __init__(self):
        self.smtp_server = settings.zoho_smtp_server
        self.smtp_port = settings.zoho_smtp_port
        self.imap_server = settings.zoho_imap_server
        self.imap_port = settings.zoho_imap_port
        self.email_address = settings.zoho_email
        self.email_password = settings.zoho_password
        self.from_name = settings.from_name

    def validate(self) -> tuple[bool, str]:
        """
        Validate email credentials are configured

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not self.email_address or not self.email_password:
            return False, "Email credentials not configured in environment variables"

        if not self.email_address or "@" not in self.email_address:
            return False, "Invalid email address"

        if not self.email_password or len(self.email_password) < 10:
            return False, "Invalid email password (use app password, not regular password)"

        return True, ""


def get_email_credentials() -> EmailCredentials:
    """Get email credentials instance"""
    return EmailCredentials()
