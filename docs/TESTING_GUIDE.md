# 🧪 Testing Guide - Before Sending 100 Emails

## ⚠️ Issues Found & How to Fix

### Issue 1: Email Placeholders (40% of emails)
Some emails have placeholders like `[Your Name]`, `[Your Company Name]`, etc.

**✅ FIX IT:**
```bash
# Run this to fix all placeholders
python fix_email_placeholders.py
```

This will replace:
- `[Your Name]` → `Aadil`
- `[Your Company Name]` → `SERP Strategists`
- `[Your Contact Information]` → `aadil@serpstrategists.com`

### Issue 2: Test Before Sending

**✅ SEND TEST EMAIL:**
```bash
# Send one test email to yourself
python test_send_email.py
```

This sends a test email to `aadil@serpstrategists.com` so you can:
1. Verify Zoho credentials work
2. Check if it lands in inbox (not spam)
3. See how the email looks

## 📧 Using Your Domain: aadil@serpstrategists.com

### ✅ YES, you can use it! Here's the strategy:

**For Initial Testing (Recommended):**
- Use your existing domain
- Send to 25-50 leads first
- Monitor spam rate

**When to Use New Domain:**
- If spam rate >10%
- If you want to separate cold outreach from main business
- If you do high-volume cold emailing (>500/month)

**Best Practice Setup:**
1. **Current domain**: Regular business emails
2. **Subdomain**: `outreach.serpstrategists.com` for cold outreach
3. **Or new domain**: Dedicated to cold email only

### 🔒 Important: Warm Up Your Email

Since you're sending 100 cold emails:

**Day 1:** Send 10-15 emails
**Day 2:** Send 20-25 emails
**Day 3:** Send 30-40 emails
**Day 4+:** Send remaining emails

This builds sender reputation gradually.

## 🚀 Complete Testing Workflow

### Step 1: Fix Placeholders
```bash
python fix_email_placeholders.py
```
Expected output: `Fixed 40 out of 100 emails`

### Step 2: Update .env File

Edit your `.env` and add:
```env
ZOHO_EMAIL=aadil@serpstrategists.com
ZOHO_PASSWORD=your-zoho-app-password-here
FROM_NAME=Aadil from SERP Strategists
```

**Get Zoho App Password:**
1. Login to Zoho Mail
2. Settings → Security → App Passwords
3. Generate new password
4. Copy and paste in .env

### Step 3: Run Database Updates

In Supabase SQL Editor:
```sql
ALTER TABLE sent_emails ADD COLUMN IF NOT EXISTS email_sent_at TIMESTAMP WITH TIME ZONE;
ALTER TABLE sent_emails ADD COLUMN IF NOT EXISTS email_status TEXT DEFAULT 'pending';
ALTER TABLE sent_emails ADD COLUMN IF NOT EXISTS reply_received BOOLEAN DEFAULT FALSE;
ALTER TABLE sent_emails ADD COLUMN IF NOT EXISTS follow_up_sent BOOLEAN DEFAULT FALSE;
ALTER TABLE sent_emails ADD COLUMN IF NOT EXISTS message_id TEXT;
ALTER TABLE leads ADD COLUMN IF NOT EXISTS email TEXT;

CREATE INDEX IF NOT EXISTS idx_sent_emails_status ON sent_emails(email_status);
```

### Step 4: Test Send
```bash
python test_send_email.py
```

**What to check:**
- ✅ Did email arrive in inbox?
- ✅ Or did it go to spam?
- ✅ Does formatting look good?
- ✅ Does sender name look professional?

### Step 5: Update Lead Emails

Your leads need email addresses. Check in Supabase:
```sql
SELECT COUNT(*) FROM leads WHERE email IS NOT NULL;
```

If count is 0, you need to add emails. If your Apollo CSV had `Email` column, it should be populated. Otherwise:

```sql
-- Update emails from your Apollo CSV or manually
UPDATE leads SET email = 'their-email@company.com' WHERE id = 1;
```

### Step 6: Start Small (Day 1)

Send to first 10-15 leads only:

```python
# Create: send_small_batch.py
from email_automation import EmailAutomation

automation = EmailAutomation()

# Get first 15 pending emails
response = automation.supabase.table("sent_emails").select(
    "*, leads!inner(email)"
).eq("email_status", "pending").limit(15).execute()

# Send just these
for email in response.data:
    if email['leads']['email']:
        # Send logic here
        pass
```

Or manually in Supabase, mark only 15 as pending, rest as 'hold':
```sql
-- Set first 15 to pending
UPDATE sent_emails
SET email_status = 'pending'
WHERE id IN (
    SELECT id FROM sent_emails ORDER BY id LIMIT 15
);

-- Set rest to hold
UPDATE sent_emails
SET email_status = 'hold'
WHERE id NOT IN (
    SELECT id FROM sent_emails ORDER BY id LIMIT 15
);
```

Then run:
```bash
python email_automation.py
```

### Step 7: Monitor Results

After 24 hours, check:
```sql
-- Check delivery status
SELECT
    email_status,
    COUNT(*) as count
FROM sent_emails
WHERE client_id = 1
GROUP BY email_status;

-- Check if any bounced
SELECT l.name, l.email, se.email_status
FROM sent_emails se
JOIN leads l ON se.lead_id = l.id
WHERE se.email_status = 'failed'
ORDER BY se.id;
```

### Step 8: Gradually Increase Volume

**If spam rate <5% after Day 1:**
- Day 2: Send 25 more
- Day 3: Send 30 more
- Day 4+: Send remaining

**If spam rate >10%:**
- Stop and investigate
- Check email content
- Consider domain reputation
- May need dedicated outreach domain

## 🔍 Troubleshooting

### Test email not received?

**Check spam folder first!**

If in spam:
1. Mark as "Not Spam"
2. Add sender to contacts
3. Check SPF/DKIM settings in Zoho

If not received at all:
1. Check Zoho sent folder
2. Verify ZOHO_EMAIL matches your account
3. Check for typos in test email address

### Authentication failed?

Common causes:
1. Using regular password instead of App Password
2. SMTP not enabled in Zoho
3. Typo in password

**Solution:**
Generate new Zoho App Password:
- Zoho Mail → Settings → Security → App Passwords

### Emails going to spam?

**Quick fixes:**
1. Personalize more (your AI already does this!)
2. Add unsubscribe link
3. Warm up domain (start small)
4. Verify SPF/DKIM records
5. Use established domain (serpstrategists.com is good!)

## 📊 Expected Results

With personalized AI emails from SERP Strategists:

**Industry average:**
- Open rate: 15-25%
- Reply rate: 1-5%

**With AI personalization (you):**
- Open rate: 25-35% (better)
- Reply rate: 5-15% (much better)
- Expected responses from 100 emails: **5-15 replies**

## ✅ Final Checklist Before Full Send

- [ ] Ran `fix_email_placeholders.py` ✅
- [ ] Added Zoho credentials to `.env` ✅
- [ ] Ran database schema updates in Supabase ✅
- [ ] Sent test email to myself ✅
- [ ] Test email landed in INBOX (not spam) ✅
- [ ] Lead emails are populated ✅
- [ ] Started with small batch (10-15) ✅
- [ ] Monitored first batch results ✅
- [ ] Ready to scale up gradually ✅

## 🚀 You're Ready!

Once all checklist items are ✅, you can start sending!

**Recommended approach:**
1. Day 1: 10-15 emails (test)
2. Day 2-3: Monitor and adjust
3. Day 4+: Ramp up to full volume

Good luck! 🎯
