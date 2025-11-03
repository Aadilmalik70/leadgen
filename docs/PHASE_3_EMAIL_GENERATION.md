# Phase 3: Email Generation & Management

## Overview
Implement email-specific endpoints for viewing, regenerating, and managing generated emails.

## Files to Create

### 1. `app/services/email_service.py`

```python
"""
Email Service
Handles email operations including retrieval, regeneration, and statistics
"""

from typing import List, Optional, Dict, Any
from datetime import datetime
from supabase import Client
from langchain_openai import ChatOpenAI

from app.models.email import Email, EmailStats, EmailGenerationResponse
from app.services.lead_service import LeadService


class EmailService:
    """Service for email management operations"""

    def __init__(self, db: Client, llm: ChatOpenAI):
        self.db = db
        self.llm = llm
        self.lead_service = LeadService(db, llm)

    async def get_emails(
        self,
        client_id: int,
        skip: int = 0,
        limit: int = 100,
        status: Optional[str] = None,
        lead_id: Optional[int] = None
    ) -> List[Email]:
        """
        Get emails with pagination and filtering

        Args:
            client_id: Client ID
            skip: Pagination offset
            limit: Maximum records to return
            status: Filter by email status
            lead_id: Filter by lead ID

        Returns:
            List of emails
        """
        query = self.db.table('emails').select('*').eq('client_id', client_id)

        if status:
            query = query.eq('status', status)

        if lead_id:
            query = query.eq('lead_id', lead_id)

        result = query.range(skip, skip + limit - 1).order('created_at', desc=True).execute()

        return [Email(**email) for email in result.data]

    async def get_email(self, email_id: int, client_id: int) -> Email:
        """
        Get single email by ID

        Args:
            email_id: Email ID
            client_id: Client ID for validation

        Returns:
            Email object

        Raises:
            ValueError: If email not found
        """
        result = self.db.table('emails').select('*').eq('id', email_id).eq('client_id', client_id).execute()

        if not result.data:
            raise ValueError(f"Email {email_id} not found")

        return Email(**result.data[0])

    async def regenerate_email(
        self,
        email_id: int,
        client_id: int,
        new_subject: Optional[str] = None
    ) -> EmailGenerationResponse:
        """
        Regenerate email content using AI

        Args:
            email_id: Email ID to regenerate
            client_id: Client ID for validation
            new_subject: Optional new subject line

        Returns:
            EmailGenerationResponse with new content

        Raises:
            ValueError: If email or lead not found
        """
        # Get existing email
        email_result = self.db.table('emails').select('*').eq('id', email_id).eq('client_id', client_id).execute()

        if not email_result.data:
            raise ValueError(f"Email {email_id} not found")

        email_data = email_result.data[0]
        lead_id = email_data['lead_id']

        # Get lead
        lead = await self.lead_service.get_lead(lead_id, client_id)

        # Scrape website for fresh research
        research_data = {}
        if lead.website:
            research_data = await self.lead_service.scrape_website(lead.website)

        # Get client context
        client_result = self.db.table('clients').select('service_description').eq('id', client_id).execute()
        client_context = client_result.data[0].get('service_description', '') if client_result.data else ''

        # Generate new email
        new_body = await self.lead_service.generate_email(lead, research_data, client_context)

        # Update email in database
        update_data = {
            'body': new_body,
            'updated_at': datetime.utcnow().isoformat()
        }

        if new_subject:
            update_data['subject'] = new_subject

        updated_result = self.db.table('emails').update(update_data).eq('id', email_id).execute()

        return EmailGenerationResponse(
            email_id=email_id,
            lead_id=lead_id,
            subject=new_subject or email_data['subject'],
            body=new_body,
            generated_at=datetime.utcnow()
        )

    async def get_email_stats(self, client_id: int) -> EmailStats:
        """
        Get email statistics for a client

        Args:
            client_id: Client ID

        Returns:
            EmailStats object with counts and metrics
        """
        # Get all emails for client
        all_emails = self.db.table('emails').select('status, replied_at').eq('client_id', client_id).execute()

        total = len(all_emails.data)
        pending = sum(1 for e in all_emails.data if e['status'] == 'pending')
        sent = sum(1 for e in all_emails.data if e['status'] == 'sent')
        replied = sum(1 for e in all_emails.data if e.get('replied_at'))
        failed = sum(1 for e in all_emails.data if e['status'] == 'failed')

        # Count follow-ups (emails with parent_email_id)
        follow_ups = self.db.table('emails').select('id').eq('client_id', client_id).not_.is_('parent_email_id', 'null').execute()
        follow_ups_sent = len(follow_ups.data)

        # Calculate reply rate
        reply_rate = (replied / sent * 100) if sent > 0 else 0.0

        return EmailStats(
            total_emails=total,
            pending=pending,
            sent=sent,
            replied=replied,
            failed=failed,
            follow_ups_sent=follow_ups_sent,
            reply_rate=round(reply_rate, 2)
        )

    async def update_email_status(
        self,
        email_id: int,
        client_id: int,
        new_status: str
    ) -> Email:
        """
        Update email status

        Args:
            email_id: Email ID
            client_id: Client ID for validation
            new_status: New status value

        Returns:
            Updated Email object
        """
        valid_statuses = ['pending', 'sent', 'failed', 'bounced']

        if new_status not in valid_statuses:
            raise ValueError(f"Invalid status. Must be one of: {valid_statuses}")

        update_data = {'status': new_status}

        if new_status == 'sent':
            update_data['sent_at'] = datetime.utcnow().isoformat()

        result = self.db.table('emails').update(update_data).eq('id', email_id).eq('client_id', client_id).execute()

        if not result.data:
            raise ValueError(f"Email {email_id} not found")

        return Email(**result.data[0])

    async def delete_email(self, email_id: int, client_id: int) -> bool:
        """
        Delete an email

        Args:
            email_id: Email ID
            client_id: Client ID for validation

        Returns:
            True if deleted successfully
        """
        result = self.db.table('emails').delete().eq('id', email_id).eq('client_id', client_id).execute()

        return len(result.data) > 0
```

### 2. `app/api/v1/emails.py`

```python
"""
Email Management API Endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from supabase import Client
from langchain_openai import ChatOpenAI

from app.dependencies import get_supabase_client, get_llm_client
from app.services.email_service import EmailService
from app.models.email import Email, EmailStats, EmailGenerationResponse

router = APIRouter(prefix="/emails", tags=["emails"])


def get_email_service(
    db: Client = Depends(get_supabase_client),
    llm: ChatOpenAI = Depends(get_llm_client)
) -> EmailService:
    """Dependency to get email service instance"""
    return EmailService(db, llm)


@router.get("", response_model=List[Email])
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


@router.get("/{email_id}", response_model=Email)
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


@router.post("/{email_id}/regenerate", response_model=EmailGenerationResponse)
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
    status: str = Query(..., regex="^(pending|sent|failed|bounced)$"),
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
```

### 3. Update `app/main.py`

Add the emails router:

```python
# Add import
from app.api.v1 import health, leads, emails

# Add router
app.include_router(emails.router, prefix="/api/v1")
```

### 4. Update `app/api/v1/__init__.py`

```python
from . import health, leads, emails

__all__ = ['health', 'leads', 'emails']
```

## Testing Phase 3

### 1. List Emails

```bash
# All emails for client
curl "http://localhost:8000/api/v1/emails?client_id=1&limit=20"

# Filter by status
curl "http://localhost:8000/api/v1/emails?client_id=1&status=pending"

# Filter by lead
curl "http://localhost:8000/api/v1/emails?client_id=1&lead_id=5"
```

### 2. Get Email Details

```bash
curl "http://localhost:8000/api/v1/emails/1?client_id=1"
```

### 3. Regenerate Email

```bash
# Regenerate with same subject
curl -X POST "http://localhost:8000/api/v1/emails/1/regenerate?client_id=1"

# Regenerate with new subject
curl -X POST "http://localhost:8000/api/v1/emails/1/regenerate?client_id=1&new_subject=New%20Subject%20Line"
```

### 4. Update Email Status

```bash
curl -X PATCH "http://localhost:8000/api/v1/emails/1/status?client_id=1&status=sent"
```

### 5. Get Statistics

```bash
curl "http://localhost:8000/api/v1/emails/stats?client_id=1"
```

### 6. Delete Email

```bash
curl -X DELETE "http://localhost:8000/api/v1/emails/1?client_id=1"
```

## Validation Checklist

- [ ] Email listing with pagination works correctly
- [ ] Filtering by status and lead_id works
- [ ] Email regeneration produces new content
- [ ] Statistics calculation is accurate
- [ ] Status updates validate allowed values
- [ ] All operations validate client_id
- [ ] Error handling is consistent

## Next Steps

After Phase 3 completion, proceed to `PHASE_4_EMAIL_AUTOMATION.md`
