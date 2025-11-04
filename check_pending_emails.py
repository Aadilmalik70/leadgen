"""
Check for pending emails in the database
"""

import os
import sys
from dotenv import load_dotenv
from supabase import create_client

# Fix encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

def check_pending():
    """Check for pending emails."""
    load_dotenv()

    supabase = create_client(
        os.getenv("SUPABASE_URL"),
        os.getenv("SUPABASE_SERVICE_KEY")
    )

    print("\n" + "="*80)
    print("CHECKING FOR PENDING EMAILS")
    print("="*80 + "\n")

    # Check emails table
    print("📊 Checking 'emails' table...")
    try:
        # Get count of all emails
        all_emails = supabase.table("emails").select("*", count='exact').execute()
        print(f"  Total emails: {all_emails.count}")

        # Get count by status
        statuses = ['pending', 'sent', 'failed', 'replied']
        for status in statuses:
            result = supabase.table("emails").select("*", count='exact').eq("email_status", status).execute()
            print(f"  Status '{status}': {result.count}")

        # Show a few sample pending emails if they exist
        pending = supabase.table("emails").select(
            "id, client_id, lead_id, subject, email_status, created_at"
        ).eq("email_status", "pending").limit(5).execute()

        if pending.data:
            print(f"\n📧 Sample pending emails (showing {len(pending.data)}):")
            for email in pending.data:
                print(f"  - ID: {email['id']}, Lead: {email['lead_id']}, Subject: {email['subject'][:50]}...")

        # Test the actual query used in email_automation.py
        print("\n🧪 Testing email_automation.py query...")
        print("   Query: emails with leads!inner join, client_id=1, status=pending")

        response = supabase.table("emails").select(
            "*, leads!inner(id, first_name, last_name, email, company_name)"
        ).eq("client_id", 1).eq("email_status", "pending").execute()

        print(f"   Result: Found {len(response.data)} emails")

        if response.data:
            print("\n✅ Sample email with lead data:")
            sample = response.data[0]
            print(f"   Email ID: {sample['id']}")
            print(f"   Subject: {sample['subject']}")
            print(f"   Lead: {sample['leads']['first_name']} {sample['leads']['last_name']}")
            print(f"   Lead Email: {sample['leads']['email']}")
            print(f"   Company: {sample['leads']['company_name']}")

    except Exception as e:
        print(f"❌ Error: {e}")

    print("\n" + "="*80 + "\n")

if __name__ == "__main__":
    check_pending()
