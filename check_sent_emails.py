"""
Check sent_emails table structure and foreign keys
"""

import os
import sys
from dotenv import load_dotenv
from supabase import create_client

# Fix encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

def check_sent_emails():
    """Check sent_emails table structure."""
    load_dotenv()

    supabase = create_client(
        os.getenv("SUPABASE_URL"),
        os.getenv("SUPABASE_SERVICE_KEY")
    )

    print("\n" + "="*80)
    print("CHECKING sent_emails TABLE")
    print("="*80 + "\n")

    # Try to insert a test record to see what columns are required/available
    print("📝 Attempting to query sent_emails with explicit column selection...")

    # Try common column names
    possible_columns = [
        'id', 'client_id', 'lead_id', 'subject', 'body', 'research_hook',
        'created_at', 'email_sent_at', 'email_status', 'reply_received',
        'reply_received_at', 'follow_up_sent', 'follow_up_sent_at',
        'message_id', 'thread_id'
    ]

    print("\nTrying to select all possible columns...")
    for col in possible_columns:
        try:
            result = supabase.table("sent_emails").select(col).limit(1).execute()
            print(f"  ✅ {col} - EXISTS")
        except Exception as e:
            if "does not exist" in str(e):
                print(f"  ❌ {col} - DOES NOT EXIST")
            else:
                print(f"  ⚠️  {col} - ERROR: {e}")

    print("\n" + "="*80)
    print("TESTING DIRECT FOREIGN KEY ACCESS")
    print("="*80 + "\n")

    # Test if we can manually join using lead_id
    print("🧪 Testing manual join: SELECT sent_emails.*, leads.*...")
    try:
        # Try to select with explicit foreign key
        result = supabase.table("sent_emails").select(
            "id, client_id, lead_id, subject, body, email_status"
        ).limit(1).execute()

        if result.data:
            print(f"  ✅ Got {len(result.data)} record(s)")
            print(f"  📋 Record structure: {result.data[0]}")

            # If we have a lead_id, try to manually fetch the lead
            if 'lead_id' in result.data[0] and result.data[0]['lead_id']:
                lead_id = result.data[0]['lead_id']
                print(f"\n  🔍 Fetching lead with id={lead_id}...")
                lead_result = supabase.table("leads").select("*").eq("id", lead_id).execute()
                if lead_result.data:
                    print(f"  ✅ Found lead: {lead_result.data[0]}")
        else:
            print("  ⚠️  No records found in sent_emails")

    except Exception as e:
        print(f"  ❌ Error: {e}")

    print("\n" + "="*80)
    print("DIAGNOSIS")
    print("="*80 + "\n")

    print("The issue is that PostgREST cannot find a FOREIGN KEY CONSTRAINT")
    print("between sent_emails and leads tables.\n")
    print("Even if sent_emails has a 'lead_id' column, PostgREST requires")
    print("an actual foreign key constraint in PostgreSQL to use the")
    print("'table!inner(...)' join syntax.\n")
    print("Solution: Either")
    print("  1. Add foreign key constraint in the database, OR")
    print("  2. Change the query to not use PostgREST automatic joins")

if __name__ == "__main__":
    check_sent_emails()
