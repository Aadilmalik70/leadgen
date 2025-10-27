"""
Configuration file for local_agent.py
Update these values to customize email generation
"""

# ========================================
# YOUR INFORMATION (Update these!)
# ========================================
YOUR_NAME = "Aadil"
YOUR_COMPANY = "SERP Strategists"
YOUR_EMAIL = "outreach@serpstrategists.com"

# ========================================
# CLIENT CONFIGURATION
# ========================================
CLIENT_ID_FOR_THIS_RUN = 1  # Change this to match your client ID in Supabase

# ========================================
# DATA SOURCE
# ========================================
CSV_FILE_PATH = "apollo-contacts-export (2).csv"  # Update with your new CSV file

# ========================================
# EMAIL SIGNATURE TEMPLATE
# ========================================
# How emails will be signed
EMAIL_SIGNATURE = f"Best,\n{YOUR_NAME}"

# Alternative signatures (uncomment to use):
# EMAIL_SIGNATURE = f"Best regards,\n{YOUR_NAME}"
# EMAIL_SIGNATURE = f"Cheers,\n{YOUR_NAME}\n{YOUR_COMPANY}"
# EMAIL_SIGNATURE = f"Thanks,\n{YOUR_NAME}"
