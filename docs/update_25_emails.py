"""
Update emails for the 25 new leads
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

CSV_FILE = "apollo-contacts-export (2).csv"

print("\n" + "="*60)
print("UPDATING 25 LEAD EMAILS FROM CSV")
print("="*60 + "\n")

# Read CSV
df = pd.read_csv(CSV_FILE)
print(f"Loaded {len(df)} rows from CSV")

# Get leads without emails
leads_response = supabase.table("leads").select("id, company_website, company_name, email").is_("email", "null").execute()
leads_db = {lead['company_website']: lead for lead in leads_response.data}

print(f"Found {len(leads_db)} leads without emails\n")

updated_count = 0

# Match CSV emails to database leads by website
for idx, row in df.iterrows():
    website = row.get('Website', '').strip()
    email = row.get('Email', '').strip()

    if not website or not email:
        continue

    # Ensure website format matches
    if not website.startswith('http'):
        website = 'https://' + website

    # Find matching lead in database
    if website in leads_db:
        lead = leads_db[website]
        supabase.table("leads").update({'email': email}).eq('id', lead['id']).execute()
        updated_count += 1
        print(f"[{updated_count}] Updated {lead['company_name']}: {email}")

print(f"\n{'='*60}")
print(f"COMPLETE: Updated {updated_count} lead emails")
print(f"{'='*60}\n")

# Verify
final_count = supabase.table("leads").select("id", count="exact").not_.is_("email", "null").execute()
print(f"Total leads with emails now: {final_count.count}")
