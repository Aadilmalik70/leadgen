"""
Check actual email content in database
"""

import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_SERVICE_KEY")
)

# Fetch first 10 emails
response = supabase.table("sent_emails").select(
    "id, subject, body, leads!inner(name, company_name)"
).limit(10).execute()

print("\n" + "="*60)
print("CHECKING YOUR GENERATED EMAILS")
print("="*60 + "\n")

for idx, email in enumerate(response.data, 1):
    print(f"\n{'='*60}")
    print(f"EMAIL #{idx}")
    print(f"{'='*60}")
    print(f"Lead: {email['leads']['name']} at {email['leads']['company_name']}")
    print(f"Subject: {email['subject']}")
    print(f"\nBody:\n{email['body']}")
    print(f"\n{'='*60}\n")

print("\n🔍 CHECKING FOR PLACEHOLDERS:")
print("="*60)

issues = []
for idx, email in enumerate(response.data, 1):
    body = email['body']
    if '[Your Name]' in body or '[your name]' in body.lower():
        issues.append(f"Email #{idx} has [Your Name] placeholder")
    if 'Best,' in body and '\n\n' in body.split('Best,')[1][:20]:
        issues.append(f"Email #{idx} may have incomplete signature")

if issues:
    print("❌ Found potential issues:")
    for issue in issues:
        print(f"  - {issue}")
else:
    print("✅ No placeholder issues found!")

print("\n" + "="*60)
