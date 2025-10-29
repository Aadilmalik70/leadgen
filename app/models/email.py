"""Email Pydantic Models"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class EmailBase(BaseModel):
    """Base email model with common fields"""
    subject: str = Field(..., description="Email subject line")
    body: str = Field(..., description="Email body content")
    research_hook: Optional[str] = Field(None, description="Research hook used in email")


class EmailCreate(EmailBase):
    """Model for creating a new email"""
    client_id: int = Field(..., description="Client ID")
    lead_id: int = Field(..., description="Lead ID")
    email_status: str = Field(default="pending", description="Email status")


class EmailUpdate(BaseModel):
    """Model for updating email status"""
    email_status: Optional[str] = None
    email_sent_at: Optional[datetime] = None
    message_id: Optional[str] = None
    reply_received: Optional[bool] = None
    reply_received_at: Optional[datetime] = None
    follow_up_sent: Optional[bool] = None
    follow_up_sent_at: Optional[datetime] = None


class Email(EmailBase):
    """Complete email model with database fields"""
    id: int
    client_id: int
    lead_id: int
    email_status: str
    email_sent_at: Optional[datetime] = None
    message_id: Optional[str] = None
    reply_received: bool = False
    reply_received_at: Optional[datetime] = None
    follow_up_sent: bool = False
    follow_up_sent_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class EmailWithLead(Email):
    """Email model with associated lead information (flat structure)"""
    lead_name: Optional[str] = None
    lead_email: Optional[str] = None
    company_name: Optional[str] = None


class LeadSummary(BaseModel):
    """Summary of lead information for nested email responses"""
    name: Optional[str] = None
    email: Optional[str] = None
    company_name: str
    role: Optional[str] = None

    class Config:
        from_attributes = True


class EmailWithNestedLead(Email):
    """Email model with nested lead object"""
    leads: Optional[LeadSummary] = None

    class Config:
        from_attributes = True


class EmailStats(BaseModel):
    """Email statistics for a client"""
    total_emails: int = Field(..., description="Total emails generated")
    pending: int = Field(..., description="Emails pending to send")
    sent: int = Field(..., description="Emails sent")
    replied: int = Field(..., description="Emails with replies")
    failed: int = Field(..., description="Failed emails")
    follow_ups_sent: int = Field(..., description="Follow-up emails sent")
    reply_rate: float = Field(..., description="Reply rate percentage")


class EmailGenerationResponse(BaseModel):
    """Response from email generation"""
    hook: str = Field(..., description="Research hook identified")
    subject: str = Field(..., description="Email subject line")
    body: str = Field(..., description="Complete email body")
    problem_hypothesis: str = Field(..., description="Business problem hypothesized")
    is_good_fit: bool = Field(..., description="Whether AI thinks this is a good fit")


class SendEmailsRequest(BaseModel):
    """Request model for sending emails"""
    client_id: int = Field(..., description="Client ID")
    batch_size: int = Field(default=10, ge=1, le=50, description="Maximum emails to send")
    delay_seconds: int = Field(default=60, ge=1, le=300, description="Delay between emails in seconds")
    run_in_background: bool = Field(default=False, description="Run as background task")


class CheckRepliesRequest(BaseModel):
    """Request model for checking replies"""
    client_id: int = Field(..., description="Client ID")
    since_days: int = Field(default=7, ge=1, le=30, description="Check replies from last N days")


class SendFollowupsRequest(BaseModel):
    """Request model for sending follow-ups"""
    client_id: int = Field(..., description="Client ID")
    days_since_sent: int = Field(default=3, ge=1, le=30, description="Days after original send to follow up")
    batch_size: int = Field(default=10, ge=1, le=50, description="Maximum follow-ups to send")


class EmailRegenerationResponse(BaseModel):
    """Response from email regeneration (Phase 3)"""
    email_id: int = Field(..., description="Email ID")
    lead_id: int = Field(..., description="Lead ID")
    subject: str = Field(..., description="Email subject line")
    body: str = Field(..., description="Regenerated email body")
    generated_at: datetime = Field(..., description="Timestamp of regeneration")
