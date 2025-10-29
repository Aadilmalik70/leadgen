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

        # Get email details with lead information
        email_result = self.db.table('sent_emails').select('*, leads(*)').eq('id', email_id).eq('client_id', client_id).execute()

        if not email_result.data:
            raise ValueError(f"Email {email_id} not found")

        email_data = email_result.data[0]
        lead_data = email_data['leads']

        # Check if already sent
        if email_data.get('email_status') == 'sent':
            return {
                'email_id': email_id,
                'status': 'skipped',
                'reason': 'already_sent'
            }

        # Validate lead has email
        if not lead_data.get('email'):
            return {
                'email_id': email_id,
                'status': 'skipped',
                'reason': 'no_lead_email'
            }

        # Prepare email
        msg = MIMEMultipart('alternative')
        msg['From'] = f"{settings.from_name} <{settings.zoho_email}>"
        msg['To'] = lead_data['email']
        msg['Subject'] = email_data['subject']

        # Add plain text version
        text_part = MIMEText(email_data['body'], 'plain')
        msg.attach(text_part)

        try:
            # Send via SMTP
            smtp = self._get_smtp_connection()
            smtp.sendmail(settings.zoho_email, lead_data['email'], msg.as_string())
            smtp.quit()

            # Update email status
            self.db.table('sent_emails').update({
                'email_status': 'sent',
                'email_sent_at': datetime.utcnow().isoformat()
            }).eq('id', email_id).execute()

            return {
                'email_id': email_id,
                'status': 'sent',
                'sent_to': lead_data['email'],
                'sent_at': datetime.utcnow().isoformat()
            }

        except Exception as e:
            # Update email status to failed
            self.db.table('sent_emails').update({
                'email_status': 'failed'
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
        emails_result = self.db.table('sent_emails').select('id').eq('client_id', client_id).eq('email_status', status_filter).limit(batch_size).execute()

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

        sent_emails = self.db.table('sent_emails').select('id, subject, leads(email)').eq('client_id', client_id).eq('email_status', 'sent').gte('email_sent_at', since_date.isoformat()).execute()

        if not sent_emails.data:
            return []

        # Create mapping of email addresses to email IDs
        email_map = {
            email_data['leads']['email']: email_data['id']
            for email_data in sent_emails.data
            if email_data.get('leads') and email_data['leads'].get('email')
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

                    self.db.table('sent_emails').update({
                        'reply_received': True,
                        'reply_received_at': datetime.utcnow().isoformat()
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

        sent_no_reply = self.db.table('sent_emails').select('id, lead_id, subject, leads(*)').eq('client_id', client_id).eq('email_status', 'sent').eq('reply_received', False).lte('email_sent_at', cutoff_date.isoformat()).eq('follow_up_sent', False).limit(batch_size).execute()

        results = []

        for email_data in sent_no_reply.data:
            lead_data = email_data.get('leads', {})
            company_name = lead_data.get('company_name', 'your company')

            # Create follow-up email
            followup_subject = f"Re: {email_data['subject']}"
            followup_body = f"""Hi,

Just following up on my previous email. I wanted to see if you had a chance to review my message about helping {company_name}.

Would love to hear your thoughts.

Best regards,
{settings.from_name}"""

            # Insert follow-up email
            followup_data = {
                'client_id': client_id,
                'lead_id': email_data['lead_id'],
                'subject': followup_subject,
                'body': followup_body,
                'email_status': 'pending',
                'created_at': datetime.utcnow().isoformat()
            }

            followup_result = self.db.table('sent_emails').insert(followup_data).execute()
            followup_id = followup_result.data[0]['id']

            # Mark original email as having follow-up sent
            self.db.table('sent_emails').update({
                'follow_up_sent': True,
                'follow_up_sent_at': datetime.utcnow().isoformat()
            }).eq('id', email_data['id']).execute()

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
            'sent': len([r for r in send_results if r['status'] == 'sent']),
            'failed': len([r for r in send_results if r['status'] == 'failed']),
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
                'sent': len([r for r in followup_results if r['status'] == 'sent']),
                'results': followup_results
            }

        results['completed_at'] = datetime.utcnow().isoformat()

        return results
