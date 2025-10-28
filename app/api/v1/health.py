"""
Health Check and Validation Endpoints
"""

from fastapi import APIRouter, Depends, HTTPException
from supabase import Client
from app.dependencies import get_supabase_client, get_email_credentials, EmailCredentials
from app.models.email import EmailStats
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

router = APIRouter(prefix="/health", tags=["Health & Validation"])


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    timestamp: datetime
    database: str
    email_credentials: str


class PreflightCheck(BaseModel):
    """Pre-flight check result"""
    check_name: str
    status: str  # "pass", "fail", "warning"
    message: str
    details: Optional[dict] = None


class PreflightResponse(BaseModel):
    """Complete pre-flight check response"""
    ready_to_send: bool
    overall_status: str  # "ready", "ready_with_warnings", "not_ready"
    checks: list[PreflightCheck]
    quick_fixes: Optional[list[str]] = None


@router.get("", response_model=HealthResponse)
async def health_check(
    db: Client = Depends(get_supabase_client),
    email_creds: EmailCredentials = Depends(get_email_credentials)
):
    """
    Basic health check endpoint

    Returns API status, version, and connectivity checks
    """
    # Check database connectivity
    try:
        db.table("clients").select("id").limit(1).execute()
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"

    # Check email credentials
    is_valid, error_msg = email_creds.validate()
    email_status = "configured" if is_valid else f"error: {error_msg}"

    return HealthResponse(
        status="healthy" if db_status == "connected" else "degraded",
        version="1.0.0",
        timestamp=datetime.now(),
        database=db_status,
        email_credentials=email_status
    )


@router.post("/preflight/{client_id}", response_model=PreflightResponse)
async def preflight_check(
    client_id: int,
    db: Client = Depends(get_supabase_client),
    email_creds: EmailCredentials = Depends(get_email_credentials)
):
    """
    Pre-flight checks before sending emails

    Validates:
    - Database schema
    - Lead emails exist
    - Email credentials configured
    - Email placeholders fixed
    - Emails marked as pending
    """
    checks: list[PreflightCheck] = []
    quick_fixes: list[str] = []

    # Check 1: Database schema
    try:
        response = db.table("sent_emails").select("email_status").limit(1).execute()
        checks.append(PreflightCheck(
            check_name="Database Schema",
            status="pass",
            message="email_status column exists"
        ))
    except Exception as e:
        checks.append(PreflightCheck(
            check_name="Database Schema",
            status="fail",
            message="email_status column missing",
            details={"error": str(e)}
        ))
        quick_fixes.append("Run database migration SQL in Supabase")

    # Check 2: Leads have emails
    try:
        total_leads = db.table("leads").select("id", count="exact").eq("client_id", client_id).execute()
        leads_with_email = db.table("leads").select("id", count="exact").eq("client_id", client_id).not_.is_("email", "null").execute()

        total = total_leads.count or 0
        with_email = leads_with_email.count or 0

        if with_email == 0:
            checks.append(PreflightCheck(
                check_name="Lead Emails",
                status="fail",
                message="No leads have email addresses",
                details={"total_leads": total, "with_email": with_email}
            ))
            quick_fixes.append("Run CSV import with email addresses or update leads manually")
        elif with_email < total:
            checks.append(PreflightCheck(
                check_name="Lead Emails",
                status="warning",
                message=f"Only {with_email}/{total} leads have emails",
                details={"total_leads": total, "with_email": with_email, "missing": total - with_email}
            ))
        else:
            checks.append(PreflightCheck(
                check_name="Lead Emails",
                status="pass",
                message="All leads have email addresses",
                details={"total_leads": total, "with_email": with_email}
            ))
    except Exception as e:
        checks.append(PreflightCheck(
            check_name="Lead Emails",
            status="fail",
            message=f"Error checking leads: {str(e)}"
        ))

    # Check 3: Email status
    try:
        pending_emails = db.table("sent_emails").select(
            "id", count="exact"
        ).eq("client_id", client_id).eq("email_status", "pending").execute()

        pending_count = pending_emails.count or 0

        if pending_count == 0:
            # Check for NULL status
            null_status = db.table("sent_emails").select(
                "id", count="exact"
            ).eq("client_id", client_id).is_("email_status", "null").execute()

            if null_status.count and null_status.count > 0:
                checks.append(PreflightCheck(
                    check_name="Email Status",
                    status="fail",
                    message=f"{null_status.count} emails have NULL status",
                    details={"null_count": null_status.count}
                ))
                quick_fixes.append("Update sent_emails SET email_status = 'pending' WHERE email_status IS NULL")
            else:
                checks.append(PreflightCheck(
                    check_name="Email Status",
                    status="warning",
                    message="No pending emails - all might already be sent"
                ))
        else:
            checks.append(PreflightCheck(
                check_name="Email Status",
                status="pass",
                message=f"{pending_count} emails ready to send",
                details={"pending_count": pending_count}
            ))
    except Exception as e:
        checks.append(PreflightCheck(
            check_name="Email Status",
            status="fail",
            message=f"Error checking email status: {str(e)}"
        ))

    # Check 4: Email placeholders
    try:
        placeholder_check = db.table("sent_emails").select("id, body").eq("client_id", client_id).limit(10).execute()

        placeholder_count = 0
        for email in placeholder_check.data:
            if '[Your Name]' in email['body'] or '[Your Company' in email['body']:
                placeholder_count += 1

        if placeholder_count > 0:
            checks.append(PreflightCheck(
                check_name="Email Placeholders",
                status="fail",
                message=f"Found placeholders in {placeholder_count}/10 checked emails",
                details={"placeholder_count": placeholder_count}
            ))
            quick_fixes.append("Fix email placeholders with proper names")
        else:
            checks.append(PreflightCheck(
                check_name="Email Placeholders",
                status="pass",
                message="No placeholders found"
            ))
    except Exception as e:
        checks.append(PreflightCheck(
            check_name="Email Placeholders",
            status="warning",
            message=f"Could not check placeholders: {str(e)}"
        ))

    # Check 5: Email credentials
    is_valid, error_msg = email_creds.validate()
    if is_valid:
        checks.append(PreflightCheck(
            check_name="Email Credentials",
            status="pass",
            message="Zoho credentials configured",
            details={"email": email_creds.email_address}
        ))
    else:
        checks.append(PreflightCheck(
            check_name="Email Credentials",
            status="fail",
            message=error_msg
        ))
        quick_fixes.append("Configure ZOHO_EMAIL and ZOHO_PASSWORD in .env file")

    # Determine overall status
    has_failures = any(check.status == "fail" for check in checks)
    has_warnings = any(check.status == "warning" for check in checks)

    if has_failures:
        overall_status = "not_ready"
        ready_to_send = False
    elif has_warnings:
        overall_status = "ready_with_warnings"
        ready_to_send = True
    else:
        overall_status = "ready"
        ready_to_send = True

    return PreflightResponse(
        ready_to_send=ready_to_send,
        overall_status=overall_status,
        checks=checks,
        quick_fixes=quick_fixes if quick_fixes else None
    )


@router.get("/stats/{client_id}", response_model=EmailStats)
async def get_email_stats(
    client_id: int,
    db: Client = Depends(get_supabase_client)
):
    """
    Get email statistics for a client

    Returns counts and metrics for email performance
    """
    try:
        # Get all emails for this client
        response = db.table("sent_emails").select("*").eq("client_id", client_id).execute()

        total_emails = len(response.data)
        pending = sum(1 for e in response.data if e.get('email_status') == 'pending')
        sent = sum(1 for e in response.data if e.get('email_status') == 'sent')
        replied = sum(1 for e in response.data if e.get('reply_received') == True)
        failed = sum(1 for e in response.data if e.get('email_status') == 'failed')
        follow_ups_sent = sum(1 for e in response.data if e.get('follow_up_sent') == True)

        # Calculate reply rate
        reply_rate = round((replied / sent * 100) if sent > 0 else 0.0, 2)

        return EmailStats(
            total_emails=total_emails,
            pending=pending,
            sent=sent,
            replied=replied,
            failed=failed,
            follow_ups_sent=follow_ups_sent,
            reply_rate=reply_rate
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching stats: {str(e)}")
