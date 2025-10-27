# 📧 Email Automation System

Automated email sending, reply tracking, and follow-up system using Zoho Mail.

## 🎯 Features

- **✉️ Send Personalized Emails**: Automatically send your AI-generated emails via Zoho SMTP
- **📬 Reply Detection**: Automatically check for replies via IMAP
- **🔄 Smart Follow-ups**: Send follow-up emails after 3 days if no reply
- **⏸️ Auto-Stop**: Stop sending if recipient replies
- **📊 Full Tracking**: Track sent status, replies, and follow-ups in Supabase

## 🛠️ Setup

### 1. Update Database Schema

Run the SQL commands in `schema_email_tracking.sql` in your Supabase SQL Editor:

```bash
# This adds tracking columns to your existing tables
```

Key additions:
- `email_status` - pending, sent, replied, follow_up_sent, failed
- `email_sent_at` - Timestamp when email was sent
- `reply_received` - Boolean flag for replies
- `follow_up_sent` - Boolean flag for follow-ups
- `message_id` - Email Message-ID for tracking threads

### 2. Configure Zoho Email

Add your Zoho credentials to `.env`:

```env
ZOHO_EMAIL=your-email@zohomail.com
ZOHO_PASSWORD=your-zoho-app-password
FROM_NAME=Your Name
```

**Important**: Use a Zoho App Password, not your regular password:
1. Go to Zoho Mail Settings → Security → App Passwords
2. Generate a new app password
3. Use that password in your `.env` file

### 3. Update Lead Emails

Make sure your leads have email addresses. You can:

**Option A**: Update existing leads manually in Supabase
```sql
-- Update leads with email from Apollo CSV data
UPDATE leads l
SET email = 'lead-email@example.com'
WHERE l.id = 1;
```

**Option B**: The email is already populated from your Apollo CSV if the `Email` column exists

## 🚀 Usage

### Run Complete Automation Cycle

The automation runs in this order:
1. Send all pending emails
2. Check inbox for replies
3. Send follow-ups (for emails sent 3+ days ago with no reply)

```bash
# Activate virtual environment
source venv/bin/activate  # Mac/Linux
# or
venv\Scripts\activate  # Windows

# Run full automation cycle
python email_automation.py
```

### Run Specific Actions

You can also import and run specific actions:

```python
from email_automation import EmailAutomation

automation = EmailAutomation()

# Send only pending emails
automation.send_pending_emails(client_id=1)

# Check only for replies
automation.check_for_replies(client_id=1)

# Send only follow-ups
automation.send_followups(client_id=1, days=3)

# Run full cycle
automation.run_full_cycle(client_id=1)
```

## 📊 Email Status Workflow

```
pending → sent → replied ✅ (STOP)
            ↓
         (3 days)
            ↓
      follow_up_sent → replied ✅ (STOP)
```

**Status Values**:
- `pending` - Generated but not sent yet
- `sent` - Email sent successfully, awaiting reply
- `replied` - Recipient replied (automation stops)
- `follow_up_sent` - Follow-up sent after 3 days
- `failed` - Failed to send
- `bounced` - Email bounced

## 🔄 Automated Follow-up Logic

The system automatically:
1. **Waits 3 days** after initial email
2. **Checks for reply** - if replied, skips follow-up
3. **Sends follow-up** - if no reply received
4. **Stops permanently** - if reply received at any point

Follow-up email format:
```
Subject: Re: [Original Subject]

Hi [First Name],

I wanted to follow up on my previous email about [Company Name].

[First line of original email]

Would you be open to a quick 15-minute call this week?

Best regards,
[Your Name]
```

## ⚙️ Configuration

### Adjust Follow-up Timing

Edit `email_automation.py` and change the `days` parameter:

```python
automation.send_followups(client_id=1, days=5)  # Follow up after 5 days instead
```

### Adjust Send Rate

To avoid hitting rate limits, adjust the delay between emails:

```python
automation.send_pending_emails(client_id=1, delay_seconds=5)  # 5 seconds between sends
```

### Customize Follow-up Template

Edit the `send_followup()` method in `email_automation.py`:

```python
def send_followup(self, email_data: Dict) -> bool:
    subject = f"Re: {email_data['original_subject']}"
    body = """Your custom follow-up template here"""
    # ...
```

## 📈 Monitoring

### Check Pending Emails

```sql
SELECT
    se.id,
    se.subject,
    l.name,
    l.email,
    l.company_name
FROM sent_emails se
JOIN leads l ON se.lead_id = l.id
WHERE se.email_status = 'pending'
    AND l.email IS NOT NULL;
```

### Check Sent Emails (Awaiting Reply)

```sql
SELECT
    se.id,
    se.subject,
    l.name,
    l.email,
    se.email_sent_at,
    NOW() - se.email_sent_at as time_since_sent
FROM sent_emails se
JOIN leads l ON se.lead_id = l.id
WHERE se.email_status = 'sent'
    AND se.reply_received = FALSE;
```

### Check Emails Needing Follow-up

```sql
SELECT
    se.id,
    se.subject,
    l.name,
    l.email,
    se.email_sent_at,
    NOW() - se.email_sent_at as days_since_sent
FROM sent_emails se
JOIN leads l ON se.lead_id = l.id
WHERE se.email_status = 'sent'
    AND se.reply_received = FALSE
    AND se.follow_up_sent = FALSE
    AND se.email_sent_at < NOW() - INTERVAL '3 days';
```

### Check Reply Rate

```sql
SELECT
    COUNT(*) FILTER (WHERE email_status = 'sent') as total_sent,
    COUNT(*) FILTER (WHERE reply_received = TRUE) as total_replies,
    ROUND(
        COUNT(*) FILTER (WHERE reply_received = TRUE) * 100.0 /
        NULLIF(COUNT(*) FILTER (WHERE email_status = 'sent'), 0),
        2
    ) as reply_rate_percent
FROM sent_emails
WHERE client_id = 1;
```

## 🔐 Security Best Practices

1. **Use App Passwords**: Never use your main Zoho password
2. **Secure .env File**: Add `.env` to `.gitignore` (already done)
3. **Rate Limiting**: Don't send too many emails too fast
4. **Monitor Bounces**: Check for bounced emails and update your list
5. **Unsubscribe**: Implement unsubscribe mechanism for compliance

## ⚠️ Important Notes

### Zoho Rate Limits

Zoho has sending limits based on your plan:
- **Free**: 25 emails/day
- **Mail Lite**: 250 emails/day
- **Mail Premium**: 500-1000 emails/day

The automation includes a 2-second delay between emails by default.

### Email Deliverability

To improve deliverability:
1. **Warm up your email** - Start with small batches
2. **Use SPF/DKIM** - Configure in Zoho settings
3. **Monitor spam score** - Use tools like Mail Tester
4. **Personalize content** - The AI already does this!
5. **Clean your list** - Remove bounces and invalid emails

### Compliance

Ensure compliance with:
- **CAN-SPAM Act** (US)
- **GDPR** (EU)
- **CASL** (Canada)

Always:
- Include your physical address
- Provide unsubscribe option
- Honor unsubscribe requests within 10 days
- Only email B2B contacts

## 🔧 Troubleshooting

### "Authentication failed"
- Check your Zoho app password
- Ensure IMAP/SMTP is enabled in Zoho settings

### "No pending emails found"
- Check if leads have email addresses
- Verify email_status is 'pending' in database

### "Reply detection not working"
- Ensure IMAP is enabled in Zoho
- Check credentials
- Verify sender email address matches exactly

### "Follow-ups not sending"
- Check if 3 days have passed
- Verify reply_received = FALSE
- Ensure follow_up_sent = FALSE

## 📅 Recommended Schedule

Use a cron job or Task Scheduler to run automation:

**Daily Schedule**:
```bash
# 9 AM: Send pending emails
# 12 PM: Check for replies
# 3 PM: Send follow-ups
# 6 PM: Final reply check
```

**Example Cron (Linux/Mac)**:
```cron
0 9 * * * cd /path/to/project && source venv/bin/activate && python email_automation.py
```

**Example Task Scheduler (Windows)**:
Create a batch file and schedule it in Task Scheduler.

## 📊 Performance Tips

1. **Batch processing**: Process in smaller batches (25-50 emails)
2. **Off-peak sending**: Send during business hours in recipient's timezone
3. **Monitor metrics**: Track open rates, reply rates, bounce rates
4. **A/B testing**: Test different subject lines and email bodies
5. **Segment leads**: Send to most engaged leads first

---

**🎉 That's it! Your automated email system is ready to go!**

For questions or issues, check the main README.md or create an issue.
