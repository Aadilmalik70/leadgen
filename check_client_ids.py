"""
Check what client_ids exist in the emails table
"""

import os
import sys
from dotenv import load_dotenv
from supabase import create_client

# Fix encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

def check_client_ids():
    """Check client IDs in emails."""
    load_dotenv()

    supabase = create_client(
        os.getenv("SUPABASE_URL"),
        os.getenv("SUPABASE_SERVICE_KEY")
    )

    print("\n" + "="*80)
    print("CHECKING CLIENT IDs")
    print("="*80 + "\n")

    # Get all clients
    print("📋 All clients in database:")
    clients = supabase.table("clients").select("*").execute()
    for client in clients.data:
        print(f"  - ID: {client['id']}, Name: {client['name']}")

    # Get distinct client_ids from emails
    print("\n📧 Client IDs in emails table:")
    emails_sample = supabase.table("emails").select("client_id").limit(10).execute()

    client_ids = set()
    for email in emails_sample.data:
        client_ids.add(email['client_id'])

    for cid in sorted(client_ids):
        count = supabase.table("emails").select("*", count='exact').eq("client_id", cid).execute()
        print(f"  - Client ID {cid}: {count.count} emails")

    # Check pending emails by client
    print("\n📊 Pending emails by client:")
    for cid in sorted(client_ids):
        count = supabase.table("emails").select("*", count='exact').eq("client_id", cid).eq("email_status", "pending").execute()
        print(f"  - Client ID {cid}: {count.count} pending emails")

    print("\n💡 Recommendation:")
    if client_ids:
        correct_client_id = max(client_ids)  # Use the client with emails
        print(f"   Update CLIENT_ID_FOR_THIS_RUN in email_automation.py to: {correct_client_id}")
    else:
        print("   No emails found in database")

    print("\n" + "="*80 + "\n")

if __name__ == "__main__":
    check_client_ids()
