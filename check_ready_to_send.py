"""
Pre-flight check - Are we ready to send emails?
"""

import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_SERVICE_KEY")
)

print("\n" + "="*60)
print("🔍 PRE-FLIGHT CHECK - Ready to Send Emails?")
print("="*60 + "\n")

issues = []
warnings = []

# Check 1: Database columns exist
print("1️⃣ Checking database schema...")
try:
    response = supabase.table("sent_emails").select("email_status").limit(1).execute()
    print("   ✅ email_status column exists")
except Exception as e:
    issues.append("❌ Database schema not updated - Run schema_email_tracking.sql in Supabase")
    print("   ❌ email_status column missing")

# Check 2: Leads have emails
print("\n2️⃣ Checking lead emails...")
try:
    total_leads = supabase.table("leads").select("id", count="exact").execute()
    leads_with_email = supabase.table("leads").select("id", count="exact").not_.is_("email", "null").execute()

    total = total_leads.count
    with_email = leads_with_email.count

    print(f"   📊 Total leads: {total}")
    print(f"   📧 Leads with email: {with_email}")

    if with_email == 0:
        issues.append("❌ No leads have email addresses - Run: python update_lead_emails.py")
        print("   ❌ No emails found")
    elif with_email < total:
        warnings.append(f"⚠️ Only {with_email}/{total} leads have emails")
        print(f"   ⚠️ Some leads missing emails ({total - with_email} missing)")
    else:
        print("   ✅ All leads have emails")
except Exception as e:
    issues.append(f"❌ Error checking leads: {str(e)}")

# Check 3: Emails are marked as pending
print("\n3️⃣ Checking email status...")
try:
    pending_emails = supabase.table("sent_emails").select(
        "id", count="exact"
    ).eq("email_status", "pending").execute()

    print(f"   📊 Pending emails: {pending_emails.count}")

    if pending_emails.count == 0:
        # Check if email_status is NULL
        null_status = supabase.table("sent_emails").select(
            "id", count="exact"
        ).is_("email_status", "null").execute()

        if null_status.count > 0:
            issues.append(f"❌ {null_status.count} emails have NULL status - Run UPDATE query to set them to 'pending'")
        else:
            warnings.append("⚠️ No pending emails - All might already be sent")
    else:
        print(f"   ✅ {pending_emails.count} emails ready to send")
except Exception as e:
    issues.append(f"❌ Error checking email status: {str(e)}")

# Check 4: Email placeholders fixed
print("\n4️⃣ Checking for placeholders...")
try:
    placeholder_check = supabase.table("sent_emails").select("id, body").execute()

    placeholder_count = 0
    for email in placeholder_check.data[:10]:  # Check first 10
        if '[Your Name]' in email['body'] or '[Your Company' in email['body']:
            placeholder_count += 1

    if placeholder_count > 0:
        issues.append("❌ Email placeholders found - Run: python fix_email_placeholders.py")
        print(f"   ❌ Found placeholders in {placeholder_count}/10 checked emails")
    else:
        print("   ✅ No placeholders found")
except Exception as e:
    warnings.append(f"⚠️ Could not check placeholders: {str(e)}")

# Check 5: Zoho credentials
print("\n5️⃣ Checking Zoho credentials...")
zoho_email = os.getenv("ZOHO_EMAIL")
zoho_password = os.getenv("ZOHO_PASSWORD")

if not zoho_email:
    issues.append("❌ ZOHO_EMAIL not set in .env")
    print("   ❌ ZOHO_EMAIL missing")
elif zoho_email == "your-email@zohomail.com":
    issues.append("❌ ZOHO_EMAIL still has default value")
    print("   ❌ ZOHO_EMAIL not configured")
else:
    print(f"   ✅ ZOHO_EMAIL: {zoho_email}")

if not zoho_password:
    issues.append("❌ ZOHO_PASSWORD not set in .env")
    print("   ❌ ZOHO_PASSWORD missing")
elif zoho_password.startswith("your-") or len(zoho_password) < 10:
    issues.append("❌ ZOHO_PASSWORD appears to be placeholder")
    print("   ❌ ZOHO_PASSWORD not configured")
else:
    print(f"   ✅ ZOHO_PASSWORD: {'*' * len(zoho_password)}")

# Final verdict
print("\n" + "="*60)

if issues:
    print("❌ NOT READY TO SEND - Fix these issues first:")
    print("="*60)
    for issue in issues:
        print(f"\n{issue}")

    print("\n" + "="*60)
    print("📋 QUICK FIX COMMANDS:")
    print("="*60)
    print("\n1. Run in Supabase SQL Editor:")
    print("   schema_email_tracking.sql")
    print("\n2. Fix email placeholders:")
    print("   python fix_email_placeholders.py")
    print("\n3. Update lead emails:")
    print("   python update_lead_emails.py")
    print("\n4. Configure Zoho in .env:")
    print("   ZOHO_EMAIL=outreach@serpstrategists.com")
    print("   ZOHO_PASSWORD=your-app-password")

elif warnings:
    print("⚠️ READY WITH WARNINGS:")
    print("="*60)
    for warning in warnings:
        print(f"\n{warning}")
    print("\n✅ You can proceed, but consider fixing warnings first")

else:
    print("✅ ALL CHECKS PASSED - READY TO SEND!")
    print("="*60)
    print("\n🚀 Run: python email_automation.py")
    print("\nOr test first: python test_send_email.py")

print("\n" + "="*60 + "\n")
