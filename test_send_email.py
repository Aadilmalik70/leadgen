"""
Test Email Sender - Send a sample email to your personal account
"""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formataddr
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

# ========================================
# CONFIGURATION - UPDATE THESE
# ========================================
TEST_EMAIL = "aadilmalik96672@gmail.com"  # Your personal Gmail for testing
YOUR_NAME = "Aadil"
FROM_NAME = "Aadil from SERP Strategists"
# ========================================

supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_SERVICE_KEY")
)

# Zoho credentials (India servers)
smtp_server = "smtp.zoho.in"  # Changed for India
smtp_port = 587
email_address = os.getenv("ZOHO_EMAIL")
email_password = os.getenv("ZOHO_PASSWORD")

if not email_address or not email_password:
    print("❌ Error: Missing ZOHO_EMAIL or ZOHO_PASSWORD in .env file")
    print("\nPlease add:")
    print("ZOHO_EMAIL=your-email@zohomail.com")
    print("ZOHO_PASSWORD=your-app-password")
    exit(1)

print("\n" + "="*60)
print("TEST EMAIL SENDER")
print("="*60 + "\n")

# Get one good email from database
response = supabase.table("sent_emails").select(
    "id, subject, body, leads!inner(name, company_name)"
).limit(1).execute()

if not response.data:
    print("❌ No emails found in database")
    exit(1)

email_data = response.data[0]

print(f"📧 Sending test email to: {TEST_EMAIL}")
print(f"📄 Using template from: {email_data['leads']['name']} at {email_data['leads']['company_name']}")
print(f"📝 Subject: {email_data['subject']}\n")

# Customize the email for testing
test_subject = f"[TEST] {email_data['subject']}"
test_body = f"""🧪 THIS IS A TEST EMAIL - Testing your email automation system

---

This is what your actual emails will look like:

{email_data['body']}

---

✅ If you received this email, your Zoho configuration is working correctly!

Next steps:
1. Check if this email landed in your inbox (not spam)
2. Verify the formatting looks good
3. If everything looks good, you're ready to send real emails!

Testing from: {email_address}
Testing to: {TEST_EMAIL}
"""

try:
    # Create message
    msg = MIMEMultipart('alternative')
    msg['From'] = formataddr((FROM_NAME, email_address))
    msg['To'] = TEST_EMAIL
    msg['Subject'] = test_subject

    # Add body
    msg.attach(MIMEText(test_body, 'plain'))

    # Connect and send
    print("🔄 Connecting to Zoho SMTP...")
    with smtplib.SMTP(smtp_server, smtp_port) as server:
        server.starttls()
        print("🔑 Authenticating...")
        server.login(email_address, email_password)
        print("📤 Sending email...")
        server.send_message(msg)

    print("\n" + "="*60)
    print("✅ TEST EMAIL SENT SUCCESSFULLY!")
    print("="*60)
    print(f"\n📬 Check your inbox: {TEST_EMAIL}")
    print("\nWhat to check:")
    print("  1. Did it arrive in INBOX or SPAM?")
    print("  2. Does the formatting look good?")
    print("  3. Does the sender name look professional?")
    print("\nIf everything looks good, you're ready to go! 🚀")
    print("\n" + "="*60 + "\n")

except smtplib.SMTPAuthenticationError:
    print("\n❌ AUTHENTICATION FAILED")
    print("\nCommon issues:")
    print("  1. Wrong password - Use Zoho App Password, not regular password")
    print("  2. SMTP not enabled in Zoho settings")
    print("\nHow to get Zoho App Password:")
    print("  1. Go to Zoho Mail → Settings → Security")
    print("  2. Scroll to 'App Passwords'")
    print("  3. Generate new password")
    print("  4. Update ZOHO_PASSWORD in .env file")

except Exception as e:
    print(f"\n❌ ERROR: {str(e)}")
    print("\nCheck your:")
    print("  1. ZOHO_EMAIL in .env")
    print("  2. ZOHO_PASSWORD in .env")
    print("  3. Internet connection")
