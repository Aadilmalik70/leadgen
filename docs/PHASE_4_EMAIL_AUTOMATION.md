# Phase 4: Email Automation

## Overview
Implement email automation endpoints for sending emails, checking replies, sending follow-ups, and running full automation cycles.

## Files to Create

### 1. `app/services/automation_service.py`

```python
"""
Email Automation Service
Handles automated email sending, reply checking, and follow-ups
"""

import smtplib
import imaplib
import email
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from supabase import Client

from app.config import settings
from app.models.email import Email, SendEmailsRequest, CheckRepliesRequest, SendFollowupsRequest


class AutomationService:
    """Service for email automation operations"""

    def __init__(self, db: Client):
        self.db = db
        self.smtp_server = "smtp.zoho.com"
        self.smtp_port = 587
        self.imap_server = "imap.zoho.com"
        self.imap_port = 993

    def _get_smtp_connection(self):
        """Create and return authenticated SMTP connection"""
        smtp = smtplib.SMTP(self.smtp_server, self.smtp_port)
        smtp.starttls()
        smtp.login(settings.zoho_email, settings.zoho_password)
        return smtp

    def _get_imap_connection(self):
        """Create and return authenticated IMAP connection"""
        imap = imaplib.IMAP4_SSL(self.imap_server, self.imap_port)
        imap.login(settings.zoho_email, settings.zoho_password)
        return imap

    async def send_email(
        self,
        email_id: int,
        client_id: int,
        delay_seconds: int = 0
    ) -> Dict[str, Any]:
        """
        Send a single email

        Args:
            email_id: Email ID to send
            client_id: Client ID for validation
            delay_seconds: Optional delay before sending

        Returns:
            Send result with status
        """
        import time

        if delay_seconds > 0:
            time.sleep(delay_seconds)

        # Get email details
        email_result = self.db.table('emails').select('*, leads(*)').eq('id', email_id).eq('client_id', client_id).execute()

        if not email_result.data:
            raise ValueError(f"Email {email_id} not found")

        email_data = email_result.data[0]
        lead_data = email_data['leads']

        # Check if already sent
        if email_data['status'] == 'sent':
            return {
                'email_id': email_id,
                'status': 'skipped',
                'reason': 'already_sent'
            }

        # Prepare email
        msg = MIMEMultipart('alternative')
        msg['From'] = f"{settings.from_name} <{settings.zoho_email}>"
        msg['To'] = lead_data['email']
        msg['Subject'] = email_data['subject']

        # Add plain text and HTML versions
        text_part = MIMEText(email_data['body'], 'plain')
        msg.attach(text_part)

        try:
            # Send via SMTP
            smtp = self._get_smtp_connection()
            smtp.sendmail(settings.zoho_email, lead_data['email'], msg.as_string())
            smtp.quit()

            # Update email status
            self.db.table('emails').update({
                'status': 'sent',
                'sent_at': datetime.utcnow().isoformat()
            }).eq('id', email_id).execute()

            return {
                'email_id': email_id,
                'status': 'sent',
                'sent_to': lead_data['email'],
                'sent_at': datetime.utcnow().isoformat()
            }

        except Exception as e:
            # Update email status to failed
            self.db.table('emails').update({
                'status': 'failed',
                'error_message': str(e)
            }).eq('id', email_id).execute()

            return {
                'email_id': email_id,
                'status': 'failed',
                'error': str(e)
            }

    async def send_batch(
        self,
        client_id: int,
        batch_size: int = 10,
        delay_seconds: int = 60,
        status_filter: str = 'pending'
    ) -> List[Dict[str, Any]]:
        """
        Send multiple emails in batch with delays

        Args:
            client_id: Client ID
            batch_size: Number of emails to send
            delay_seconds: Delay between emails
            status_filter: Email status to filter

        Returns:
            List of send results
        """
        # Get pending emails
        emails_result = self.db.table('emails').select('id').eq('client_id', client_id).eq('status', status_filter).limit(batch_size).execute()

        results = []

        for idx, email_data in enumerate(emails_result.data):
            # Add delay between emails (except first one)
            delay = delay_seconds if idx > 0 else 0

            try:
                result = await self.send_email(email_data['id'], client_id, delay)
                results.append(result)
            except Exception as e:
                results.append({
                    'email_id': email_data['id'],
                    'status': 'error',
                    'error': str(e)
                })

        return results

    async def check_replies(
        self,
        client_id: int,
        since_days: int = 7
    ) -> List[Dict[str, Any]]:
        """
        Check IMAP inbox for replies to sent emails

        Args:
            client_id: Client ID
            since_days: Check replies from last N days

        Returns:
            List of detected replies
        """
        # Get sent emails from last N days
        since_date = datetime.utcnow() - timedelta(days=since_days)

        sent_emails = self.db.table('emails').select('id, subject, leads(email)').eq('client_id', client_id).eq('status', 'sent').gte('sent_at', since_date.isoformat()).execute()

        if not sent_emails.data:
            return []

        # Create mapping of email addresses to email IDs
        email_map = {
            email_data['leads']['email']: email_data['id']
            for email_data in sent_emails.data
        }

        replies_found = []

        try:
            # Connect to IMAP
            imap = self._get_imap_connection()
            imap.select('INBOX')

            # Search for emails from our leads
            for lead_email in email_map.keys():
                # Search for emails from this address
                _, message_ids = imap.search(None, f'FROM "{lead_email}"')

                for msg_id in message_ids[0].split():
                    _, msg_data = imap.fetch(msg_id, '(RFC822)')

                    email_message = email.message_from_bytes(msg_data[0][1])

                    # Get email details
                    subject = email_message['Subject']
                    date_str = email_message['Date']

                    # Parse body
                    body = ""
                    if email_message.is_multipart():
                        for part in email_message.walk():
                            if part.get_content_type() == "text/plain":
                                body = part.get_payload(decode=True).decode()
                                break
                    else:
                        body = email_message.get_payload(decode=True).decode()

                    # Update email in database
                    email_id = email_map[lead_email]

                    self.db.table('emails').update({
                        'replied_at': datetime.utcnow().isoformat(),
                        'reply_body': body[:1000]  # Store first 1000 chars
                    }).eq('id', email_id).execute()

                    replies_found.append({
                        'email_id': email_id,
                        'from': lead_email,
                        'subject': subject,
                        'replied_at': date_str,
                        'body_preview': body[:200]
                    })

            imap.close()
            imap.logout()

        except Exception as e:
            return [{
                'error': str(e),
                'status': 'imap_error'
            }]

        return replies_found

    async def send_followups(
        self,
        client_id: int,
        days_since_sent: int = 3,
        batch_size: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Send follow-up emails to leads who haven't replied

        Args:
            client_id: Client ID
            days_since_sent: Send follow-up after N days
            batch_size: Maximum follow-ups to send

        Returns:
            List of follow-up send results
        """
        # Get sent emails without replies, older than N days
        cutoff_date = datetime.utcnow() - timedelta(days=days_since_sent)

        sent_no_reply = self.db.table('emails').select('id, lead_id, subject, leads(*)').eq('client_id', client_id).eq('status', 'sent').is_('replied_at', 'null').lte('sent_at', cutoff_date.isoformat()).limit(batch_size).execute()

        results = []

        for email_data in sent_no_reply.data:
            # Check if follow-up already sent
            existing_followup = self.db.table('emails').select('id').eq('parent_email_id', email_data['id']).execute()

            if existing_followup.data:
                results.append({
                    'email_id': email_data['id'],
                    'status': 'skipped',
                    'reason': 'followup_already_sent'
                })
                continue

            # Create follow-up email
            followup_subject = f"Re: {email_data['subject']}"
            followup_body = f"""Hi,

Just following up on my previous email. I wanted to see if you had a chance to review my message about helping {email_data['leads']['company_name']}.

Would love to hear your thoughts.

Best regards,
{settings.from_name}"""

            # Insert follow-up email
            followup_data = {
                'client_id': client_id,
                'lead_id': email_data['lead_id'],
                'parent_email_id': email_data['id'],
                'subject': followup_subject,
                'body': followup_body,
                'status': 'pending',
                'created_at': datetime.utcnow().isoformat()
            }

            followup_result = self.db.table('emails').insert(followup_data).execute()
            followup_id = followup_result.data[0]['id']

            # Send the follow-up
            try:
                send_result = await self.send_email(followup_id, client_id)
                results.append(send_result)
            except Exception as e:
                results.append({
                    'email_id': followup_id,
                    'status': 'error',
                    'error': str(e)
                })

        return results

    async def run_automation_cycle(
        self,
        client_id: int,
        send_count: int = 10,
        check_replies: bool = True,
        send_followups: bool = True,
        delay_seconds: int = 60
    ) -> Dict[str, Any]:
        """
        Run a full automation cycle

        1. Send pending emails
        2. Check for replies
        3. Send follow-ups if enabled

        Args:
            client_id: Client ID
            send_count: Number of emails to send
            check_replies: Whether to check for replies
            send_followups: Whether to send follow-ups
            delay_seconds: Delay between sends

        Returns:
            Combined results from all operations
        """
        results = {
            'client_id': client_id,
            'started_at': datetime.utcnow().isoformat(),
            'operations': {}
        }

        # 1. Send emails
        send_results = await self.send_batch(client_id, send_count, delay_seconds)
        results['operations']['send'] = {
            'count': len(send_results),
            'results': send_results
        }

        # 2. Check replies
        if check_replies:
            reply_results = await self.check_replies(client_id)
            results['operations']['replies'] = {
                'count': len(reply_results),
                'results': reply_results
            }

        # 3. Send follow-ups
        if send_followups:
            followup_results = await self.send_followups(client_id)
            results['operations']['followups'] = {
                'count': len(followup_results),
                'results': followup_results
            }

        results['completed_at'] = datetime.utcnow().isoformat()

        return results
```

### 2. `app/api/v1/automation.py`

```python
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
    background_tasks: BackgroundTasks = None,
    run_in_background: bool = False,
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
            'message': 'Automation cycle queued for execution'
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
```

### 3. Update `app/main.py`

Add the automation router:

```python
# Add import
from app.api.v1 import health, leads, emails, automation

# Add router
app.include_router(automation.router, prefix="/api/v1")
```

### 4. Update `app/api/v1/__init__.py`

```python
from . import health, leads, emails, automation

__all__ = ['health', 'leads', 'emails', 'automation']
```

## Testing Phase 4

### 1. Send Emails

```bash
# Send batch
curl -X POST "http://localhost:8000/api/v1/automation/send" \
  -H "Content-Type: application/json" \
  -d '{
    "client_id": 1,
    "batch_size": 5,
    "delay_seconds": 30,
    "run_in_background": false
  }'
```

### 2. Check Replies

```bash
curl -X POST "http://localhost:8000/api/v1/automation/check-replies" \
  -H "Content-Type: application/json" \
  -d '{
    "client_id": 1,
    "since_days": 7
  }'
```

### 3. Send Follow-ups

```bash
curl -X POST "http://localhost:8000/api/v1/automation/send-followups" \
  -H "Content-Type: application/json" \
  -d '{
    "client_id": 1,
    "days_since_sent": 3,
    "batch_size": 5
  }'
```

### 4. Run Full Cycle

```bash
curl -X POST "http://localhost:8000/api/v1/automation/run-cycle?client_id=1&send_count=10&check_replies=true&send_followups=true&delay_seconds=60"
```

## Validation Checklist

- [ ] Email sending works via Zoho SMTP
- [ ] Delays between emails are respected
- [ ] Failed sends are marked correctly
- [ ] IMAP reply checking detects responses
- [ ] Follow-ups are only sent once per email
- [ ] Background tasks execute properly
- [ ] Full automation cycle completes all steps
- [ ] Error handling prevents crashes

## Security Considerations

- Ensure Zoho credentials are never exposed in responses
- Rate limit automation endpoints to prevent abuse
- Validate email addresses before sending
- Log all send attempts for auditing
- Implement retry logic for failed sends

## Final Migration Complete

After Phase 4, your entire lead generation system will be accessible via FastAPI:

- ✅ Phase 1: Health & Validation
- ✅ Phase 2: Lead Management
- ✅ Phase 3: Email Generation
- ✅ Phase 4: Email Automation

All original Python scripts are now replaced with API endpoints!
