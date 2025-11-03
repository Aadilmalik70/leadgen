"""
Update lead emails from Apollo CSV
"""

import os
import pandas as pd
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_SERVICE_KEY")
)

CSV_FILE = "apollo-contacts-export (1).csv"

print("\n" + "="*60)
print("UPDATING LEAD EMAILS FROM APOLLO CSV")
print("="*60 + "\n")

# Read CSV
df = pd.read_csv(CSV_FILE)

print(f"✅ Loaded {len(df)} rows from CSV")

# Check if Email column exists
if "Email" not in df.columns:
    print("❌ Error: 'Email' column not found in CSV")
    print(f"Available columns: {df.columns.tolist()}")
    exit(1)

# Get all leads from database
leads_response = supabase.table("leads").select("id, company_website, email").execute()
leads_db = {lead['company_website']: lead for lead in leads_response.data}

print(f"✅ Found {len(leads_db)} leads in database")

updated_count = 0

# Match CSV emails to database leads by website
for idx, row in df.iterrows():
    website = row.get('Website', '').strip()
    email = row.get('Email', '').strip()

    if not website or not email:
        continue

    # Find matching lead in database
    if website in leads_db:
        lead = leads_db[website]

        # Update if email is missing or different
        if not lead.get('email') or lead['email'] != email:
            supabase.table("leads").update({
                'email': email
            }).eq('id', lead['id']).execute()

            updated_count += 1
            print(f"✅ Updated lead #{lead['id']}: {email}")

print(f"\n{'='*60}")
print(f"✅ COMPLETE: Updated {updated_count} lead emails")
print(f"{'='*60}\n")

# Verify
final_count = supabase.table("leads").select("id").not_.is_("email", "null").execute()
print(f"📊 Total leads with emails: {len(final_count.data)}")
