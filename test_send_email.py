"""
Test Email Sender - Send a sample email to your personal account
"""

import os
import smtplib
import ssl
from email.message import EmailMessage
from email.utils import formataddr
from dotenv import load_dotenv
from supabase import create_client
import uuid

load_dotenv()

# ========================================
# CONFIGURATION - UPDATE THESE
# ========================================
TEST_EMAIL = "khananwar305@gmail.com"  # Your personal Gmail for testing
YOUR_NAME = "Aadil"
FROM_NAME = "Aadil from SERP Strategists"
# ========================================

supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_SERVICE_KEY")
)

# Zoho credentials (India servers)
# smtp_server = "smtp.zoho.in"  # Changed for India
# smtp_port = 587
email_address = os.getenv("FROM_EMAIL", "aadil@serpstrategists.com")
email_password = os.getenv("ZOHO_PASSWORD")
# from_email = os.getenv("FROM_EMAIL", "aadil@serpstrategists.com")
# from_name = os.getenv("FROM_NAME", "SERP Strategists")

smtp_server = "smtp-relay.brevo.com"
smtp_port = 587
smtp_username = "9a5e0f001@smtp-brevo.com"  # Literal string, required by Brevo
smtp_password = os.getenv("BREVO_API_KEY")

if not email_address or not email_password:
    print("❌ Error: Missing ZOHO_EMAIL or ZOHO_PASSWORD in .env file")
    print("\nPlease add:")
    print("ZOHO_EMAIL=your-email@zohomail.com")
    print("ZOHO_PASSWORD=your-app-password")
    exit(1)

print("\n" + "="*60)
print("TEST EMAIL SENDER")
print("="*60 + "\n")

# Customize the email for testing
test_subject = f"Testing Brevo Delivery"
test_body = f"""Hi {YOUR_NAME},

This is just a quick test to confirm that our Brevo setup is working correctly.
If you received this message in your inbox — success!

Best,
Aadil
SERP Strategists
"""

def send_test_email(
    smtp_server,
    smtp_port,
    smtp_username,
    smtp_password,
    from_name,
    from_email,
    to_name,
    to_email,
    subject,
    body
):
    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = formataddr((from_name, from_email))
    msg['To'] = formataddr((to_name, to_email))
    msg.set_content(body)

    # Set Message-ID header before sending
    message_id = f"<{uuid.uuid4()}@{smtp_server}>"
    msg['Message-ID'] = message_id

    try:
        if smtp_port == 465:
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL(smtp_server, smtp_port, context=context) as server:
                server.login(smtp_username, smtp_password)
                server.send_message(msg)
        elif smtp_port == 587:
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                server.login(smtp_username, smtp_password)
                server.send_message(msg)
        else:
            print(f"  ❌ Invalid port {smtp_port}. Use 465 or 587.")
            return None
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
        return None
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        print("\nCheck your:")
        print("  1. ZOHO_EMAIL in .env")
        print("  2. ZOHO_PASSWORD in .env")
        print("  3. Internet connection")
        return None

    print(f"  ✅ Sent to {to_name} ({to_email})")
    return message_id

# Call the function to send the test email
send_test_email(
    smtp_server=smtp_server,
    smtp_port=smtp_port,
    smtp_username=smtp_username,
    smtp_password=smtp_password,
    from_name=FROM_NAME,
    from_email=email_address,
    to_name=YOUR_NAME,
    to_email=TEST_EMAIL,
    subject=test_subject,
    body=test_body
)
