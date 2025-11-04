"""
Supabase Schema Inspector
Fetches and displays the actual database schema from live Supabase instance
"""

import os
import sys
from dotenv import load_dotenv
from supabase import create_client
import json

# Fix encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

def inspect_schema():
    """Inspect the actual Supabase database schema."""
    load_dotenv()

    # Connect to Supabase
    supabase = create_client(
        os.getenv("SUPABASE_URL"),
        os.getenv("SUPABASE_SERVICE_KEY")
    )

    print("\n" + "="*80)
    print("SUPABASE SCHEMA INSPECTOR")
    print("="*80 + "\n")

    # Query to get all tables
    print("📊 Fetching all tables in public schema...")
    tables_query = """
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
        ORDER BY table_name;
    """

    try:
        result = supabase.rpc('exec_sql', {'query': tables_query}).execute()
        print(f"Note: RPC method not available by default.\n")
    except Exception as e:
        print(f"RPC not available: {e}\n")

    # Alternative: Use Supabase to query actual table data
    print("🔍 Checking for key tables...")

    tables_to_check = ['sent_emails', 'clients', 'leads']
    existing_tables = {}

    for table_name in tables_to_check:
        try:
            # Try to select from the table (limit 0 to just check structure)
            result = supabase.table(table_name).select("*").limit(0).execute()
            existing_tables[table_name] = "✅ EXISTS"
            print(f"  ✅ {table_name} - EXISTS")
        except Exception as e:
            existing_tables[table_name] = f"❌ NOT FOUND: {str(e)}"
            print(f"  ❌ {table_name} - NOT FOUND")

    print("\n" + "="*80)
    print("CHECKING FOREIGN KEY RELATIONSHIPS")
    print("="*80 + "\n")

    # Test the actual queries from email_automation.py
    print("🧪 Testing query: sent_emails with leads join...")
    try:
        result = supabase.table("sent_emails").select(
            "*, leads!inner(id, name, email, company_name)"
        ).limit(1).execute()
        print("  ✅ Query with 'leads' relationship WORKS!")
        print(f"     Columns available: {list(result.data[0].keys()) if result.data else 'No data'}")
    except Exception as e:
        print(f"  ❌ Query with 'leads' relationship FAILED")
        print(f"     Error: {e}")

    print("\n🧪 Testing query: sent_emails with clients join...")
    try:
        result = supabase.table("sent_emails").select(
            "*, clients!inner(id, name, email, company_name)"
        ).limit(1).execute()
        print("  ✅ Query with 'clients' relationship WORKS!")
        print(f"     Columns available: {list(result.data[0].keys()) if result.data else 'No data'}")
    except Exception as e:
        print(f"  ❌ Query with 'clients' relationship FAILED")
        print(f"     Error: {e}")

    print("\n" + "="*80)
    print("INSPECTING sent_emails TABLE STRUCTURE")
    print("="*80 + "\n")

    # Get actual data from sent_emails to see its structure
    try:
        result = supabase.table("sent_emails").select("*").limit(1).execute()
        if result.data:
            print("📋 sent_emails table columns:")
            for key in result.data[0].keys():
                value = result.data[0][key]
                value_type = type(value).__name__
                print(f"  - {key}: {value_type} = {value}")
        else:
            print("  ⚠️  Table is empty - cannot inspect column structure from data")

            # Try to get schema another way
            print("\n  Attempting to query with all possible columns...")
            result = supabase.table("sent_emails").select("*").execute()
            print(f"  Response keys: {result.data}")

    except Exception as e:
        print(f"  ❌ Error reading sent_emails: {e}")

    print("\n" + "="*80)
    print("INSPECTING clients TABLE STRUCTURE")
    print("="*80 + "\n")

    try:
        result = supabase.table("clients").select("*").limit(1).execute()
        if result.data:
            print("📋 clients table columns:")
            for key in result.data[0].keys():
                value = result.data[0][key]
                value_type = type(value).__name__
                print(f"  - {key}: {value_type} = {value}")
        else:
            print("  ⚠️  Table is empty")
    except Exception as e:
        print(f"  ❌ Error reading clients: {e}")

    print("\n" + "="*80)
    print("INSPECTING leads TABLE STRUCTURE")
    print("="*80 + "\n")

    try:
        result = supabase.table("leads").select("*").limit(1).execute()
        if result.data:
            print("📋 leads table columns:")
            for key in result.data[0].keys():
                value = result.data[0][key]
                value_type = type(value).__name__
                print(f"  - {key}: {value_type} = {value}")
        else:
            print("  ⚠️  Table is empty")
    except Exception as e:
        print(f"  ❌ Error reading leads: {e}")

    print("\n" + "="*80)
    print("RECOMMENDATIONS")
    print("="*80 + "\n")

    print("Based on the error message, Supabase PostgREST cannot find a foreign key")
    print("relationship between 'sent_emails' and 'leads'.\n")
    print("Possible causes:")
    print("  1. The 'leads' table doesn't exist")
    print("  2. The foreign key constraint is missing in the database")
    print("  3. The foreign key uses a different name (e.g., 'client_id' instead of 'lead_id')")
    print("\nCheck the results above to determine which table actually has the relationship.")

    print("\n" + "="*80 + "\n")

if __name__ == "__main__":
    inspect_schema()
