"""
Fix placeholder issues in generated emails
"""

import os
import re
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_SERVICE_KEY")
)

# Your details (update these)
YOUR_NAME = "Aadil"  # Change to your full name if needed
YOUR_COMPANY = "SERP Strategists"
YOUR_CONTACT = "aadil@serpstrategists.com"

print("\n" + "="*60)
print("FIXING EMAIL PLACEHOLDERS")
print("="*60 + "\n")

# Fetch all emails
response = supabase.table("sent_emails").select("id, subject, body").execute()

fixed_count = 0
total_count = len(response.data)

for email in response.data:
    original_body = email['body']
    fixed_body = original_body

    # Fix all placeholder variations
    # Name placeholders
    fixed_body = re.sub(r'\[Your Name\]', YOUR_NAME, fixed_body, flags=re.IGNORECASE)

    # Company placeholders - all variations
    fixed_body = re.sub(r'\[Your Company Name\]', YOUR_COMPANY, fixed_body, flags=re.IGNORECASE)
    fixed_body = re.sub(r'\[Your Company\]', YOUR_COMPANY, fixed_body, flags=re.IGNORECASE)
    fixed_body = re.sub(r'\[Our Company\]', YOUR_COMPANY, fixed_body, flags=re.IGNORECASE)
    fixed_body = re.sub(r'\[your company\]', YOUR_COMPANY, fixed_body, flags=re.IGNORECASE)
    fixed_body = re.sub(r'\[our company\]', YOUR_COMPANY, fixed_body, flags=re.IGNORECASE)
    fixed_body = re.sub(r'\[Company Name\]', YOUR_COMPANY, fixed_body, flags=re.IGNORECASE)
    fixed_body = re.sub(r'\[company name\]', YOUR_COMPANY, fixed_body, flags=re.IGNORECASE)

    # Contact placeholders
    fixed_body = re.sub(r'\[Your Contact Information\]', YOUR_CONTACT, fixed_body, flags=re.IGNORECASE)
    fixed_body = re.sub(r'\[Your Email\]', YOUR_CONTACT, fixed_body, flags=re.IGNORECASE)
    fixed_body = re.sub(r'\[Contact Info\]', YOUR_CONTACT, fixed_body, flags=re.IGNORECASE)

    # Fix signature formatting issues
    # Replace "Best, [Your Name]" pattern
    fixed_body = re.sub(r'Best,\s*\[Your Name\]', f'Best,\n{YOUR_NAME}', fixed_body, flags=re.IGNORECASE)

    # Replace standalone "[Your Name]" at end
    fixed_body = re.sub(r'\n+\[Your Name\]\s*$', f'\n\nBest,\n{YOUR_NAME}', fixed_body, flags=re.IGNORECASE)

    # If changes were made, update the database
    if fixed_body != original_body:
        supabase.table("sent_emails").update({
            'body': fixed_body
        }).eq('id', email['id']).execute()
        fixed_count += 1
        print(f"✅ Fixed email #{email['id']}")

print(f"\n{'='*60}")
print(f"✅ COMPLETE: Fixed {fixed_count} out of {total_count} emails")
print(f"{'='*60}\n")
