"""
Email Automation Agent
Sends personalized emails via Zeptomail, tracks replies, and sends follow-ups.
"""

import os
import sys
import time
import smtplib
import ssl
import imaplib
import email
from email.message import EmailMessage
from email.utils import formataddr, parseaddr
from datetime import datetime, timedelta
from dotenv import load_dotenv
from supabase import create_client, Client
from typing import List, Dict, Optional

# Fix encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Configuration
CLIENT_ID_FOR_THIS_RUN = 2  # Change this to match your client ID (ProspectBot)


class EmailAutomation:
    """Automated email sending and follow-up system."""

    def __init__(self):
        """Initialize email automation with Zeptomail credentials."""
        load_dotenv()

        # Configurable batch size for sending emails
        self.max_batch = int(os.getenv("EMAIL_BATCH_SIZE", "50"))

        # Supabase
        self.supabase: Client = create_client(
            os.getenv("SUPABASE_URL"),
            os.getenv("SUPABASE_SERVICE_KEY")
        )

        # Zeptomail SMTP Credentials
        # self.smtp_server = "smtp.zeptomail.in"
        # self.smtp_port = 587
        # self.smtp_username = "emailapikey"
        # self.smtp_password = os.getenv("ZEPTOMAIL_PASSWORD", "PHtE6r0KR7jtgm8v8RQD5fXtEMKiNYws/etgLQEUt9oXX/ZVF01Qo499wz6yqh94B6QRHf+dnIg9uO/PtOLQcWbvMm1JX2qyqK3sx/VYSPOZsbq6x00etlkbckHUU4PmdN9v3CDVv9vTNA==")

# Brevo SMTP credentials
        self.smtp_server = "smtp-relay.brevo.com"
        self.smtp_port = 587
        self.smtp_username = "9a5e0f001@smtp-brevo.com"  # Literal string, required by Brevo
        self.smtp_password = os.getenv("BREVO_API_KEY")  # Store your Brevo API key in .env

        # Email addresses
        self.from_email = os.getenv("FROM_EMAIL", "aadil@serpstrategists.com")
        self.from_name = os.getenv("FROM_NAME", "SERP Strategists")

        # IMAP for reply checking (if using Zoho for receiving)
        self.imap_server = os.getenv("IMAP_SERVER", "imap.zoho.in")
        self.imap_port = int(os.getenv("IMAP_PORT", "993"))
        self.imap_email = os.getenv("IMAP_EMAIL", self.from_email)
        self.imap_password = os.getenv("IMAP_PASSWORD", "")

    def fetch_pending_emails(self, client_id: int) -> List[Dict]:
        """
        Fetch emails that are ready to be sent.

        Args:
            client_id: Client ID to filter emails

        Returns:
            List of email records with lead information
        """
        print("📥 Fetching pending emails from database...")

        response = self.supabase.table("emails").select(
            "*, leads!inner(id, first_name, last_name, email, company_name)"
        ).eq("client_id", client_id).eq(
            "email_status", "pending"
        ).execute()
        print(response,"response")
        emails = []
        for record in response.data:
            # Only include if lead has an email address
            if record['leads']['email']:
                # Combine first_name and last_name
                full_name = f"{record['leads']['first_name']} {record['leads']['last_name']}".strip()
                emails.append({
                    'sent_email_id': record['id'],
                    'lead_id': record['lead_id'],
                    'subject': record['subject'],
                    'body': record['body'],
                    'to_email': record['leads']['email'],
                    'to_name': full_name,
                    'company_name': record['leads']['company_name']
                })

        print(f"✅ Found {len(emails)} emails ready to send")
        return emails

    def send_email(self, to_email: str, to_name: str, subject: str, body: str) -> Optional[str]:
        """
        Send email via Zeptomail SMTP.

        Args:
            to_email: Recipient email address
            to_name: Recipient name
            subject: Email subject
            body: Email body (plain text)

        Returns:
            Message-ID if successful, None if failed
        """
        try:
            # Create message using EmailMessage
            msg = EmailMessage()
            msg['Subject'] = subject
            msg['From'] = formataddr((self.from_name, self.from_email))
            msg['To'] = formataddr((to_name, to_email))
            msg.set_content(body)

            # Send via Zeptomail SMTP
            if self.smtp_port == 465:
                # Use SSL
                context = ssl.create_default_context()
                with smtplib.SMTP_SSL(self.smtp_server, self.smtp_port, context=context) as server:
                    server.login(self.smtp_username, self.smtp_password)
                    server.send_message(msg)
            elif self.smtp_port == 587:
                # Use STARTTLS
                with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                    server.starttls()
                    server.login(self.smtp_username, self.smtp_password)
                    server.send_message(msg)
            else:
                print(f"  ❌ Invalid port {self.smtp_port}. Use 465 or 587.")
                return None

            # Extract Message-ID
            message_id = msg.get('Message-ID', f"<{int(time.time())}@{self.smtp_server}>")

            print(f"  ✅ Sent to {to_name} ({to_email})")
            return message_id

        except Exception as e:
            print(f"  ❌ Failed to send to {to_email}: {str(e)}")
            return None

    def update_email_status(self, sent_email_id: int, status: str, message_id: Optional[str] = None):
        """
        Update email status in database.

        Args:
            sent_email_id: ID of the emails record
            status: New status (sent, failed, etc.)
            message_id: Email Message-ID for tracking
        """
        update_data = {
            'email_status': status,
        }

        if status == 'sent':
            update_data['email_sent_at'] = datetime.now().isoformat()
            if message_id:
                update_data['message_id'] = message_id

        self.supabase.table("emails").update(update_data).eq(
            'id', sent_email_id
        ).execute()

    def send_pending_emails(self, client_id: int, delay_seconds: int = 60, max_batch: int = None):
        """
        Send pending emails for a client with rate limiting.

        Args:
            client_id: Client ID
            delay_seconds: Delay between sends to avoid rate limiting (default: 60s)
            max_batch: Maximum emails to send in this batch (default: self.max_batch)
        """
        print("\n" + "="*60)
        print("📧 EMAIL SENDING PROCESS")
        print("="*60 + "\n")

        if max_batch is None:
            max_batch = self.max_batch

        emails = self.fetch_pending_emails(client_id)

        if not emails:
            print("✅ No pending emails to send.")
            return

        # Limit batch size
        if len(emails) > max_batch:
            print(f"⚠️  Found {len(emails)} pending emails")
            print(f"⚠️  Sending only {max_batch} emails this batch (to avoid rate limits)")
            emails = emails[:max_batch]

        print(f"📤 Sending {len(emails)} emails with {delay_seconds}s delay between each...\n")

        for idx, email_data in enumerate(emails, 1):
            print(f"[{idx}/{len(emails)}] Sending to {email_data['to_name']} at {email_data['company_name']}...")

            message_id = self.send_email(
                to_email=email_data['to_email'],
                to_name=email_data['to_name'],
                subject=email_data['subject'],
                body=email_data['body']
            )

            if message_id:
                self.update_email_status(
                    email_data['sent_email_id'],
                    'sent',
                    message_id
                )
            else:
                self.update_email_status(
                    email_data['sent_email_id'],
                    'failed'
                )

            # Delay between sends
            if idx < len(emails):
                print(f"  ⏳ Waiting {delay_seconds}s before next email...")
                time.sleep(delay_seconds)

        print("\n" + "="*60)
        print("✅ EMAIL SENDING COMPLETE")
        print("="*60 + "\n")

    def check_for_replies(self, client_id: int):
        """
        Check IMAP inbox for replies to sent emails.

        Args:
            client_id: Client ID
        """
        print("\n" + "="*60)
        print("📬 CHECKING FOR REPLIES")
        print("="*60 + "\n")

        if not self.imap_password:
            print("⚠️  IMAP credentials not configured. Skipping reply check.")
            return

        try:
            # Connect to IMAP
            mail = imaplib.IMAP4_SSL(self.imap_server, self.imap_port)
            mail.login(self.imap_email, self.imap_password)
            mail.select('INBOX')

            # Get sent emails with message IDs
            response = self.supabase.table("emails").select(
                "id, message_id, leads!inner(email)"
            ).eq("client_id", client_id).eq(
                "email_status", "sent"
            ).eq("reply_received", False).execute()

            sent_emails = {r['leads']['email']: r for r in response.data if r.get('message_id')}

            if not sent_emails:
                print("✅ No emails awaiting replies.")
                mail.logout()
                return

            print(f"🔍 Checking {len(sent_emails)} sent emails for replies...\n")

            # Search for emails from leads
            for lead_email, sent_record in sent_emails.items():
                # Search for emails from this sender
                search_criteria = f'FROM "{lead_email}"'
                _, message_numbers = mail.search(None, search_criteria)

                if message_numbers[0]:
                    # Found reply!
                    print(f"  ✅ Reply received from {lead_email}")

                    # Mark as replied
                    self.supabase.table("emails").update({
                        'reply_received': True,
                        'reply_received_at': datetime.now().isoformat(),
                        'email_status': 'replied'
                    }).eq('id', sent_record['id']).execute()

            mail.logout()
            print("\n✅ Reply check complete")

        except Exception as e:
            print(f"❌ Error checking replies: {str(e)}")

    def fetch_emails_needing_followup(self, client_id: int, days: int = 3) -> List[Dict]:
        """
        Fetch emails that need follow-up (sent X days ago, no reply, no follow-up sent).

        Args:
            client_id: Client ID
            days: Number of days after which to follow up

        Returns:
            List of email records needing follow-up
        """
        print(f"📥 Fetching emails needing follow-up (sent {days}+ days ago)...")

        cutoff_date = (datetime.now() - timedelta(days=days)).isoformat()

        response = self.supabase.table("emails").select(
            "*, leads!inner(id, first_name, last_name, email, company_name)"
        ).eq("client_id", client_id).eq(
            "email_status", "sent"
        ).eq("reply_received", False).eq(
            "follow_up_sent", False
        ).lt("email_sent_at", cutoff_date).execute()

        emails = []
        for record in response.data:
            if record['leads']['email']:
                # Combine first_name and last_name
                full_name = f"{record['leads']['first_name']} {record['leads']['last_name']}".strip()
                emails.append({
                    'sent_email_id': record['id'],
                    'original_subject': record['subject'],
                    'original_body': record['body'],
                    'to_email': record['leads']['email'],
                    'to_name': full_name,
                    'company_name': record['leads']['company_name'],
                    'sent_at': record['email_sent_at']
                })

        print(f"✅ Found {len(emails)} emails needing follow-up")
        return emails

    def send_followup(self, email_data: Dict) -> bool:
        """
        Send a follow-up email.

        Args:
            email_data: Email data including original email info

        Returns:
            True if successful, False otherwise
        """
        # Create follow-up email
        subject = f"Re: {email_data['original_subject']}"
        body = f"""Hi {email_data['to_name'].split()[0]},

I wanted to follow up on my previous email about {email_data['company_name']}.

{email_data['original_body'].split(chr(10))[0]}

Would you be open to a quick 15-minute call this week?

Best regards,
{self.from_name}"""

        message_id = self.send_email(
            to_email=email_data['to_email'],
            to_name=email_data['to_name'],
            subject=subject,
            body=body
        )

        if message_id:
            # Update database
            self.supabase.table("emails").update({
                'follow_up_sent': True,
                'follow_up_sent_at': datetime.now().isoformat()
            }).eq('id', email_data['sent_email_id']).execute()
            return True

        return False

    def send_followups(self, client_id: int, days: int = 3, delay_seconds: int = 60):
        """
        Send follow-up emails.

        Args:
            client_id: Client ID
            days: Days after original send to follow up
            delay_seconds: Delay between sends
        """
        print("\n" + "="*60)
        print("📧 FOLLOW-UP EMAIL PROCESS")
        print("="*60 + "\n")

        emails = self.fetch_emails_needing_followup(client_id, days)

        if not emails:
            print("✅ No follow-up emails needed.")
            return

        print(f"📤 Sending {len(emails)} follow-up emails...\n")

        for idx, email_data in enumerate(emails, 1):
            print(f"[{idx}/{len(emails)}] Follow-up to {email_data['to_name']} at {email_data['company_name']}...")

            success = self.send_followup(email_data)

            if not success:
                print(f"  ❌ Failed to send follow-up")

            # Delay between sends
            if idx < len(emails):
                print(f"  ⏳ Waiting {delay_seconds}s before next email...")
                time.sleep(delay_seconds)

        print("\n" + "="*60)
        print("✅ FOLLOW-UP SENDING COMPLETE")
        print("="*60 + "\n")

    def run_full_cycle(self, client_id: int):
        """
        Run complete email automation cycle:
        1. Send pending emails
        2. Check for replies
        3. Send follow-ups

        Args:
            client_id: Client ID to process
        """
        print("\n" + "="*60)
        print("🤖 EMAIL AUTOMATION - FULL CYCLE")
        print("="*60 + "\n")

        # Step 1: Send pending emails
        self.send_pending_emails(client_id, max_batch=self.max_batch)

        # Step 2: Check for replies
        self.check_for_replies(client_id)

        # Step 3: Send follow-ups
        self.send_followups(client_id, days=3)

        print("\n" + "="*60)
        print("✅ FULL CYCLE COMPLETE")
        print("="*60 + "\n")


def main():
    """Main entry point."""
    automation = EmailAutomation()
    automation.run_full_cycle(CLIENT_ID_FOR_THIS_RUN)


if __name__ == "__main__":
    main()
