"""
Check what email-related tables actually exist in the database
"""

import os
import sys
from dotenv import load_dotenv
from supabase import create_client

# Fix encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

def check_tables():
    """Check for email-related tables."""
    load_dotenv()

    supabase = create_client(
        os.getenv("SUPABASE_URL"),
        os.getenv("SUPABASE_SERVICE_KEY")
    )

    print("\n" + "="*80)
    print("CHECKING EMAIL TABLES")
    print("="*80 + "\n")

    # Check for different possible table names
    possible_tables = ['emails', 'sent_emails', 'email', 'outreach_emails']

    for table_name in possible_tables:
        try:
            result = supabase.table(table_name).select("*").limit(1).execute()
            print(f"✅ {table_name} - EXISTS")

            if result.data:
                print(f"   Columns: {list(result.data[0].keys())}")
            else:
                # Try to get count
                count_result = supabase.table(table_name).select("*", count='exact').execute()
                print(f"   Table is empty (count: {count_result.count})")
        except Exception as e:
            if "does not exist" in str(e) or "relation" in str(e):
                print(f"❌ {table_name} - DOES NOT EXIST")
            else:
                print(f"⚠️  {table_name} - ERROR: {str(e)[:100]}")

    print("\n" + "="*80)
    print("CHECKING 'emails' TABLE STRUCTURE")
    print("="*80 + "\n")

    try:
        # Try to get structure from emails table
        result = supabase.table("emails").select("*").limit(1).execute()
        if result.data:
            print("📋 'emails' table columns:")
            for key in result.data[0].keys():
                value = result.data[0][key]
                value_type = type(value).__name__
                print(f"  - {key}: {value_type}")
        else:
            print("  Table exists but is empty")

        # Check if it has the foreign key to leads
        print("\n🧪 Testing join with leads...")
        try:
            result = supabase.table("emails").select(
                "*, leads!inner(id, first_name, last_name, email)"
            ).limit(1).execute()
            print("  ✅ Join with leads WORKS!")
        except Exception as e:
            print(f"  ❌ Join with leads FAILED: {e}")

    except Exception as e:
        print(f"❌ Could not access 'emails' table: {e}")

    print("\n" + "="*80 + "\n")

if __name__ == "__main__":
    check_tables()
