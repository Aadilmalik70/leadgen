"""
Email Service
Handles email operations including retrieval, regeneration, and statistics
"""

from typing import List, Optional
from datetime import datetime
from supabase import Client
from langchain_openai import ChatOpenAI

from app.models.email import Email, EmailStats, EmailRegenerationResponse, EmailWithNestedLead, LeadSummary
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
    ) -> List[EmailWithNestedLead]:
        """
        Get emails with pagination and filtering

        Args:
            client_id: Client ID
            skip: Pagination offset
            limit: Maximum records to return
            status: Filter by email status
            lead_id: Filter by lead ID

        Returns:
            List of emails with nested lead data
        """
        # Fetch emails
        query = self.db.table('sent_emails').select('*').eq('client_id', client_id)

        if status:
            query = query.eq('email_status', status)

        if lead_id:
            query = query.eq('lead_id', lead_id)

        result = query.range(skip, skip + limit - 1).order('created_at', desc=True).execute()

        # Fetch associated leads for all emails
        email_list = []
        for email_data in result.data:
            lead_result = self.db.table('leads').select('name, email, company_name, role').eq('id', email_data['lead_id']).execute()

            lead_summary = None
            if lead_result.data:
                lead_summary = LeadSummary(**lead_result.data[0])

            email_with_lead = EmailWithNestedLead(**email_data, leads=lead_summary)
            email_list.append(email_with_lead)

        return email_list

    async def get_email(self, email_id: int, client_id: int) -> EmailWithNestedLead:
        """
        Get single email by ID

        Args:
            email_id: Email ID
            client_id: Client ID for validation

        Returns:
            Email object with nested lead data

        Raises:
            ValueError: If email not found
        """
        # Fetch email
        result = self.db.table('sent_emails').select('*').eq('id', email_id).eq('client_id', client_id).execute()

        if not result.data:
            raise ValueError(f"Email {email_id} not found")

        email_data = result.data[0]

        # Fetch associated lead
        lead_result = self.db.table('leads').select('name, email, company_name, role').eq('id', email_data['lead_id']).execute()

        lead_summary = None
        if lead_result.data:
            lead_summary = LeadSummary(**lead_result.data[0])

        return EmailWithNestedLead(**email_data, leads=lead_summary)

    async def regenerate_email(
        self,
        email_id: int,
        client_id: int,
        new_subject: Optional[str] = None
    ) -> EmailRegenerationResponse:
        """
        Regenerate email content using AI

        Args:
            email_id: Email ID to regenerate
            client_id: Client ID for validation
            new_subject: Optional new subject line

        Returns:
            EmailRegenerationResponse with new content

        Raises:
            ValueError: If email or lead not found
        """
        # Get existing email
        email_result = self.db.table('sent_emails').select('*').eq('id', email_id).eq('client_id', client_id).execute()

        if not email_result.data:
            raise ValueError(f"Email {email_id} not found")

        email_data = email_result.data[0]
        lead_id = email_data['lead_id']

        # Get lead
        lead = await self.lead_service.get_lead(lead_id, client_id)

        # Scrape website for fresh research
        research_data = {}
        if lead.company_website:
            research_data = await self.lead_service.scrape_website(lead.company_website)

        # Get client context
        try:
            client_result = self.db.table('clients').select('service_description').eq('id', client_id).execute()
            client_context = client_result.data[0].get('service_description', '') if client_result.data else ''
        except Exception:
            client_context = ''

        # Generate new email
        new_body = await self.lead_service.generate_email(lead, research_data, client_context)

        # Update email in database
        update_data = {
            'body': new_body,
            'updated_at': datetime.utcnow().isoformat()
        }

        if new_subject:
            update_data['subject'] = new_subject

        self.db.table('sent_emails').update(update_data).eq('id', email_id).execute()

        return EmailRegenerationResponse(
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
        all_emails = self.db.table('sent_emails').select('email_status, reply_received_at').eq('client_id', client_id).execute()

        total = len(all_emails.data)
        pending = sum(1 for e in all_emails.data if e.get('email_status') == 'pending')
        sent = sum(1 for e in all_emails.data if e.get('email_status') == 'sent')
        replied = sum(1 for e in all_emails.data if e.get('reply_received_at'))
        failed = sum(1 for e in all_emails.data if e.get('email_status') == 'failed')

        # Count follow-ups (check if follow_up_sent field exists and is true)
        follow_ups_sent = sum(1 for e in all_emails.data if e.get('follow_up_sent', False))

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

        update_data = {'email_status': new_status}

        if new_status == 'sent':
            update_data['email_sent_at'] = datetime.utcnow().isoformat()

        result = self.db.table('sent_emails').update(update_data).eq('id', email_id).eq('client_id', client_id).execute()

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
        result = self.db.table('sent_emails').delete().eq('id', email_id).eq('client_id', client_id).execute()

        return len(result.data) > 0
