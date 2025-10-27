"""
Send emails VERY slowly to avoid Zoho rate limits
"""

import os
from dotenv import load_dotenv
from email_automation import EmailAutomation

load_dotenv()

CLIENT_ID = 1

# Configuration
BATCH_SIZE = 5        # Send 5 emails per batch
DELAY_SECONDS = 120   # 2 minutes between each email

automation = EmailAutomation()

print("\n" + "="*60)
print("🐌 SLOW SEND MODE")
print("="*60)
print(f"Batch size: {BATCH_SIZE} emails")
print(f"Delay: {DELAY_SECONDS} seconds ({DELAY_SECONDS/60} minutes) between emails")
print(f"Total time: ~{(BATCH_SIZE * DELAY_SECONDS)/60:.1f} minutes")
print("="*60 + "\n")

# Send with custom settings
automation.send_pending_emails(
    client_id=CLIENT_ID,
    delay_seconds=DELAY_SECONDS,
    max_batch=BATCH_SIZE
)

print("\n✅ Batch complete. Run again to send next batch.")
