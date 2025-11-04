"""
Add missing foreign key constraint between sent_emails and leads tables
"""

import os
import sys
from dotenv import load_dotenv
import psycopg2
from urllib.parse import urlparse

# Fix encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

def add_foreign_key():
    """Add foreign key constraint to the database."""
    load_dotenv()

    print("\n" + "="*80)
    print("ADDING FOREIGN KEY CONSTRAINT")
    print("="*80 + "\n")

    # Parse Supabase URL to get connection details
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_SERVICE_KEY")

    # Extract database details from Supabase URL
    # Format: https://PROJECT_ID.supabase.co
    url_parts = urlparse(supabase_url)
    project_id = url_parts.hostname.split('.')[0]

    # Supabase PostgreSQL connection details
    # Format: postgresql://postgres:[PASSWORD]@db.[PROJECT_ID].supabase.co:5432/postgres
    print("⚠️  IMPORTANT: Direct PostgreSQL connection requires database password")
    print("   This is different from the Supabase service key (JWT token)\n")

    db_password = input("Enter your Supabase database password: ").strip()

    if not db_password:
        print("❌ Database password is required!")
        return

    # Construct connection string
    conn_string = f"postgresql://postgres:{db_password}@db.{project_id}.supabase.co:5432/postgres"

    print("\n🔌 Connecting to database...")

    try:
        # Connect to PostgreSQL
        conn = psycopg2.connect(conn_string)
        conn.autocommit = False
        cursor = conn.cursor()

        print("✅ Connected successfully!\n")

        # Check if constraint already exists
        print("🔍 Checking for existing foreign key constraint...")
        cursor.execute("""
            SELECT constraint_name
            FROM information_schema.table_constraints
            WHERE table_name = 'sent_emails'
                AND constraint_type = 'FOREIGN KEY'
                AND constraint_name = 'fk_sent_emails_lead'
        """)

        existing = cursor.fetchone()

        if existing:
            print("✅ Foreign key constraint already exists!")
            cursor.close()
            conn.close()
            return

        print("⚠️  Constraint does not exist. Adding now...\n")

        # Add the foreign key constraint
        print("📝 Executing: ALTER TABLE sent_emails ADD CONSTRAINT...")

        sql = """
        ALTER TABLE sent_emails
        ADD CONSTRAINT fk_sent_emails_lead
        FOREIGN KEY (lead_id)
        REFERENCES leads(id)
        ON DELETE CASCADE;
        """

        cursor.execute(sql)
        conn.commit()

        print("✅ Foreign key constraint added successfully!\n")

        # Verify it was added
        print("🔍 Verifying constraint...")
        cursor.execute("""
            SELECT
                tc.constraint_name,
                tc.table_name,
                kcu.column_name,
                ccu.table_name AS foreign_table_name,
                ccu.column_name AS foreign_column_name
            FROM information_schema.table_constraints AS tc
            JOIN information_schema.key_column_usage AS kcu
                ON tc.constraint_name = kcu.constraint_name
                AND tc.table_schema = kcu.table_schema
            JOIN information_schema.constraint_column_usage AS ccu
                ON ccu.constraint_name = tc.constraint_name
                AND ccu.table_schema = tc.table_schema
            WHERE tc.constraint_type = 'FOREIGN KEY'
                AND tc.table_name = 'sent_emails'
                AND tc.constraint_name = 'fk_sent_emails_lead';
        """)

        result = cursor.fetchone()
        if result:
            print(f"✅ Constraint verified:")
            print(f"   Table: {result[1]}")
            print(f"   Column: {result[2]}")
            print(f"   References: {result[3]}.{result[4]}")
        else:
            print("⚠️  Could not verify constraint")

        cursor.close()
        conn.close()

        print("\n" + "="*80)
        print("SUCCESS! You can now run email_automation.py")
        print("="*80 + "\n")

    except psycopg2.Error as e:
        print(f"❌ Database error: {e}")
        print(f"   Error code: {e.pgcode}")
        print(f"   Error message: {e.pgerror}")

        if conn:
            conn.rollback()
            conn.close()

    except Exception as e:
        print(f"❌ Error: {e}")

        if conn:
            conn.rollback()
            conn.close()

if __name__ == "__main__":
    add_foreign_key()
