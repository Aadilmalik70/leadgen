# 🚀 Quick Start Guide

Complete setup guide for the B2B Lead Generation & Email Automation System.

## 📋 What You Have

1. **Lead Generation Agent** (`local_agent.py`)
   - ✅ 100 personalized emails already generated
   - ✅ All leads and emails stored in Supabase
   - ✅ Ready to send

2. **Email Automation System** (`email_automation.py`)
   - 📧 Sends emails via Zoho
   - 📬 Checks for replies
   - 🔄 Sends follow-ups after 3 days
   - ⏸️ Stops if they reply

## ⚡ Quick Setup (5 Minutes)

### Step 1: Update Database Schema

Copy and paste this into your Supabase SQL Editor:

```sql
ALTER TABLE sent_emails ADD COLUMN IF NOT EXISTS email_sent_at TIMESTAMP WITH TIME ZONE;
ALTER TABLE sent_emails ADD COLUMN IF NOT EXISTS email_status TEXT DEFAULT 'pending';
ALTER TABLE sent_emails ADD COLUMN IF NOT EXISTS reply_received BOOLEAN DEFAULT FALSE;
ALTER TABLE sent_emails ADD COLUMN IF NOT EXISTS reply_received_at TIMESTAMP WITH TIME ZONE;
ALTER TABLE sent_emails ADD COLUMN IF NOT EXISTS follow_up_sent BOOLEAN DEFAULT FALSE;
ALTER TABLE sent_emails ADD COLUMN IF NOT EXISTS follow_up_sent_at TIMESTAMP WITH TIME ZONE;
ALTER TABLE sent_emails ADD COLUMN IF NOT EXISTS message_id TEXT;

ALTER TABLE leads ADD COLUMN IF NOT EXISTS email TEXT;

CREATE INDEX IF NOT EXISTS idx_sent_emails_status ON sent_emails(email_status);
CREATE INDEX IF NOT EXISTS idx_sent_emails_reply ON sent_emails(reply_received);
```

Click **RUN** ✅

### Step 2: Get Zoho App Password

1. Go to [Zoho Mail](https://mail.zoho.com)
2. Click **Settings** (gear icon) → **Security**
3. Scroll to **App Passwords**
4. Click **Generate New Password**
5. Name it "Lead Gen Bot"
6. Copy the generated password

### Step 3: Update .env File

Add these lines to your `.env` file:

```env
ZOHO_EMAIL=your-email@zohomail.com
ZOHO_PASSWORD=paste-app-password-here
FROM_NAME=Your Name
```

### Step 4: Verify Lead Emails

Your Apollo CSV should have already populated emails. Check in Supabase:

```sql
SELECT COUNT(*) FROM leads WHERE email IS NOT NULL;
```

If emails are missing, update them:

```sql
-- Update from your Apollo CSV data or manually
UPDATE leads SET email = 'lead@company.com' WHERE id = 1;
```

## 🎯 Running the System

### Send All 100 Emails

```bash
# Windows
run_email_automation.bat

# Mac/Linux
./run_email_automation.sh
```

This will:
1. ✉️ Send all 100 pending emails
2. 📬 Check for any replies
3. 🔄 Send follow-ups (if any emails were sent 3+ days ago)

### Run Specific Actions

**Send emails only:**
```python
from email_automation import EmailAutomation
automation = EmailAutomation()
automation.send_pending_emails(client_id=1)
```

**Check replies only:**
```python
automation.check_for_replies(client_id=1)
```

**Send follow-ups only:**
```python
automation.send_followups(client_id=1, days=3)
```

## 📅 Recommended Workflow

### Day 1: Initial Send
```bash
python email_automation.py
```
- Sends all 100 emails
- Each email is 2 seconds apart (to avoid rate limits)
- Takes ~3-4 minutes total

### Day 2-3: Check for Replies
```bash
# Run once or twice per day
python email_automation.py
```
- Checks inbox for replies
- Marks replied leads (stops future emails to them)

### Day 4+: Send Follow-ups
```bash
python email_automation.py
```
- Automatically sends follow-ups to non-responders after 3 days
- Skips anyone who replied
- Continues checking for replies

## 📊 Monitor Progress

### Check Sent Emails
```sql
SELECT
    COUNT(*) FILTER (WHERE email_status = 'pending') as pending,
    COUNT(*) FILTER (WHERE email_status = 'sent') as sent,
    COUNT(*) FILTER (WHERE email_status = 'replied') as replied,
    COUNT(*) FILTER (WHERE follow_up_sent = TRUE) as followups_sent
FROM sent_emails
WHERE client_id = 1;
```

### View Recent Activity
```sql
SELECT
    l.name,
    l.company_name,
    se.subject,
    se.email_status,
    se.email_sent_at,
    se.reply_received
FROM sent_emails se
JOIN leads l ON se.lead_id = l.id
WHERE se.client_id = 1
ORDER BY se.email_sent_at DESC NULLS LAST
LIMIT 20;
```

### Calculate Reply Rate
```sql
SELECT
    COUNT(*) FILTER (WHERE email_status = 'sent') as total_sent,
    COUNT(*) FILTER (WHERE reply_received = TRUE) as replies,
    ROUND(
        COUNT(*) FILTER (WHERE reply_received = TRUE) * 100.0 /
        NULLIF(COUNT(*) FILTER (WHERE email_status = 'sent'), 0),
        2
    ) as reply_rate_percent
FROM sent_emails
WHERE client_id = 1;
```

## 🔄 Automation Options

### Option 1: Manual (Recommended for Start)
Run the script daily to check progress:
```bash
python email_automation.py
```

### Option 2: Scheduled (Windows Task Scheduler)
1. Open Task Scheduler
2. Create Basic Task
3. Trigger: Daily at 9 AM
4. Action: Start a program
5. Program: `C:\path\to\run_email_automation.bat`

### Option 3: Cron Job (Mac/Linux)
```bash
# Edit crontab
crontab -e

# Add this line (runs daily at 9 AM)
0 9 * * * cd /path/to/simple-local-agent && ./run_email_automation.sh
```

## 🎯 Expected Results

With 100 personalized emails:

**Industry Average B2B Cold Email Stats:**
- Open Rate: 15-25%
- Reply Rate: 1-5%
- Follow-up increases reply rate by 2-3x

**Your Personalized AI Emails (Should Perform Better):**
- Expected Opens: 20-30 emails
- Expected Replies: 3-8 responses
- After Follow-ups: 5-15 total responses

## ⚠️ Important Notes

### Rate Limits
- **Zoho Free**: 25 emails/day
- **Zoho Paid**: 250-1000 emails/day

Adjust send rate if needed:
```python
automation.send_pending_emails(client_id=1, delay_seconds=5)  # Slower
```

### Email Deliverability Tips
1. Start slow (25-50 emails first day)
2. Monitor spam folder
3. Use your real Zoho account (not a new one)
4. Ensure SPF/DKIM configured in Zoho
5. Personal email domains perform better than generic ones

### Compliance
- Only email B2B contacts
- Include unsubscribe option
- Honor unsubscribe requests
- Follow CAN-SPAM, GDPR, CASL regulations

## 🐛 Troubleshooting

**"Authentication failed"**
→ Use App Password, not regular password

**"No pending emails"**
→ Check: `SELECT * FROM sent_emails WHERE email_status = 'pending'`

**"No emails have lead emails"**
→ Update leads table with email addresses

**Emails going to spam**
→ Warm up your account, start with smaller batches

**Rate limit exceeded**
→ Increase delay_seconds parameter

## 📚 Next Steps

1. **Day 1**: Send first batch of emails
2. **Day 2-3**: Monitor replies in Zoho and Supabase
3. **Day 4**: Let system send follow-ups automatically
4. **Week 2**: Analyze results and generate more leads

## 🎉 You're Ready!

Run this command to start:
```bash
python email_automation.py
```

Your 100 personalized emails will start sending automatically!

---

**Need Help?**
- Check `EMAIL_AUTOMATION_README.md` for detailed docs
- Check `README.md` for lead generation docs
- All your generated emails are in Supabase `sent_emails` table
