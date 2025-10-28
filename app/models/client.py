"""Client Pydantic Models"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class ClientBase(BaseModel):
    """Base client model with common fields"""
    name: str = Field(..., description="Client company name")
    value_proposition: str = Field(..., description="Client's value proposition for email generation")
    email_persona: str = Field(..., description="AI persona/tone for email generation")


class ClientCreate(ClientBase):
    """Model for creating a new client"""
    pass


class ClientUpdate(BaseModel):
    """Model for updating an existing client"""
    name: Optional[str] = None
    value_proposition: Optional[str] = None
    email_persona: Optional[str] = None


class Client(ClientBase):
    """Complete client model with database fields"""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
