"""
Email Automation API Endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from supabase import Client

from app.dependencies import get_supabase_client
from app.services.automation_service import AutomationService
from app.models.email import (
    SendEmailsRequest,
    CheckRepliesRequest,
    SendFollowupsRequest
)

router = APIRouter(prefix="/automation", tags=["automation"])


def get_automation_service(
    db: Client = Depends(get_supabase_client)
) -> AutomationService:
    """Dependency to get automation service instance"""
    return AutomationService(db)


@router.post("/send")
async def send_emails(
    request: SendEmailsRequest,
    background_tasks: BackgroundTasks,
    service: AutomationService = Depends(get_automation_service)
):
    """
    Send emails in batch

    Parameters:
    - client_id: Client ID
    - batch_size: Number of emails to send (default: 10)
    - delay_seconds: Delay between emails in seconds (default: 60)
    - run_in_background: If true, run as background task

    Returns send results or background task confirmation
    """
    if request.run_in_background:
        background_tasks.add_task(
            service.send_batch,
            request.client_id,
            request.batch_size,
            request.delay_seconds
        )
        return {
            'status': 'queued',
            'message': f'Queued {request.batch_size} emails for sending',
            'client_id': request.client_id
        }
    else:
        results = await service.send_batch(
            request.client_id,
            request.batch_size,
            request.delay_seconds
        )

        return {
            'status': 'completed',
            'sent_count': len([r for r in results if r['status'] == 'sent']),
            'failed_count': len([r for r in results if r['status'] == 'failed']),
            'skipped_count': len([r for r in results if r['status'] == 'skipped']),
            'results': results
        }


@router.post("/check-replies")
async def check_replies(
    request: CheckRepliesRequest,
    service: AutomationService = Depends(get_automation_service)
):
    """
    Check IMAP inbox for replies to sent emails

    Parameters:
    - client_id: Client ID
    - since_days: Check replies from last N days (default: 7)

    Returns list of detected replies
    """
    results = await service.check_replies(
        request.client_id,
        request.since_days
    )

    return {
        'client_id': request.client_id,
        'replies_found': len(results),
        'results': results
    }


@router.post("/send-followups")
async def send_followups(
    request: SendFollowupsRequest,
    service: AutomationService = Depends(get_automation_service)
):
    """
    Send follow-up emails to leads who haven't replied

    Parameters:
    - client_id: Client ID
    - days_since_sent: Send follow-up after N days (default: 3)
    - batch_size: Maximum follow-ups to send (default: 10)

    Returns list of follow-up send results
    """
    results = await service.send_followups(
        request.client_id,
        request.days_since_sent,
        request.batch_size
    )

    return {
        'client_id': request.client_id,
        'followups_sent': len([r for r in results if r['status'] == 'sent']),
        'results': results
    }


@router.post("/run-cycle")
async def run_automation_cycle(
    client_id: int,
    send_count: int = 10,
    check_replies: bool = True,
    send_followups: bool = True,
    delay_seconds: int = 60,
    run_in_background: bool = False,
    background_tasks: BackgroundTasks = None,
    service: AutomationService = Depends(get_automation_service)
):
    """
    Run full automation cycle

    Operations performed:
    1. Send pending emails
    2. Check for replies (if enabled)
    3. Send follow-ups (if enabled)

    Parameters:
    - client_id: Client ID
    - send_count: Number of emails to send
    - check_replies: Check for new replies
    - send_followups: Send follow-up emails
    - delay_seconds: Delay between sends
    - run_in_background: Run as background task
    """
    if run_in_background and background_tasks:
        background_tasks.add_task(
            service.run_automation_cycle,
            client_id,
            send_count,
            check_replies,
            send_followups,
            delay_seconds
        )
        return {
            'status': 'queued',
            'message': 'Automation cycle queued for execution',
            'client_id': client_id
        }
    else:
        results = await service.run_automation_cycle(
            client_id,
            send_count,
            check_replies,
            send_followups,
            delay_seconds
        )

        return results
