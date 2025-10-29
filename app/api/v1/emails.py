"""
Email Management API Endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from supabase import Client
from langchain_openai import ChatOpenAI

from app.dependencies import get_supabase_client, get_llm_client
from app.services.email_service import EmailService
from app.models.email import Email, EmailStats, EmailRegenerationResponse, EmailWithNestedLead

router = APIRouter(prefix="/emails", tags=["emails"])


def get_email_service(
    db: Client = Depends(get_supabase_client),
    llm: ChatOpenAI = Depends(get_llm_client)
) -> EmailService:
    """Dependency to get email service instance"""
    return EmailService(db, llm)


@router.get("", response_model=List[EmailWithNestedLead])
async def list_emails(
    client_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    status: Optional[str] = Query(None),
    lead_id: Optional[int] = Query(None),
    service: EmailService = Depends(get_email_service)
):
    """
    List emails with pagination and filtering

    Query parameters:
    - client_id: Filter by client ID (required)
    - skip: Number of records to skip (pagination)
    - limit: Maximum number of records to return
    - status: Filter by status (pending, sent, failed, bounced)
    - lead_id: Filter by specific lead
    """
    emails = await service.get_emails(client_id, skip, limit, status, lead_id)
    return emails


@router.get("/stats", response_model=EmailStats)
async def get_email_stats(
    client_id: int,
    service: EmailService = Depends(get_email_service)
):
    """
    Get email statistics for a client

    Returns counts for pending, sent, replied, failed emails
    and calculates reply rate
    """
    stats = await service.get_email_stats(client_id)
    return stats


@router.get("/{email_id}", response_model=EmailWithNestedLead)
async def get_email(
    email_id: int,
    client_id: int,
    service: EmailService = Depends(get_email_service)
):
    """Get single email details by ID"""
    try:
        email = await service.get_email(email_id, client_id)
        return email
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/{email_id}/regenerate", response_model=EmailRegenerationResponse)
async def regenerate_email(
    email_id: int,
    client_id: int,
    new_subject: Optional[str] = Query(None),
    service: EmailService = Depends(get_email_service)
):
    """
    Regenerate email content using AI

    This will:
    1. Re-scrape the lead's website for fresh data
    2. Generate new personalized email content
    3. Update the email in the database
    4. Optionally update the subject line
    """
    try:
        result = await service.regenerate_email(email_id, client_id, new_subject)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.patch("/{email_id}/status", response_model=Email)
async def update_email_status(
    email_id: int,
    client_id: int,
    status: str = Query(..., pattern="^(pending|sent|failed|bounced)$"),
    service: EmailService = Depends(get_email_service)
):
    """
    Update email status

    Valid statuses: pending, sent, failed, bounced
    """
    try:
        email = await service.update_email_status(email_id, client_id, status)
        return email
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{email_id}")
async def delete_email(
    email_id: int,
    client_id: int,
    service: EmailService = Depends(get_email_service)
):
    """Delete an email"""
    success = await service.delete_email(email_id, client_id)

    if not success:
        raise HTTPException(status_code=404, detail=f"Email {email_id} not found")

    return {"message": f"Email {email_id} deleted successfully"}
