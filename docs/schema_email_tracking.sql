-- ============================================================
-- Email Tracking Schema Updates
-- ============================================================
-- Add these columns to your existing tables in Supabase

-- Update sent_emails table to track email sending status
ALTER TABLE sent_emails ADD COLUMN IF NOT EXISTS email_sent_at TIMESTAMP WITH TIME ZONE;
ALTER TABLE sent_emails ADD COLUMN IF NOT EXISTS email_status TEXT DEFAULT 'pending';
ALTER TABLE sent_emails ADD COLUMN IF NOT EXISTS reply_received BOOLEAN DEFAULT FALSE;
ALTER TABLE sent_emails ADD COLUMN IF NOT EXISTS reply_received_at TIMESTAMP WITH TIME ZONE;
ALTER TABLE sent_emails ADD COLUMN IF NOT EXISTS follow_up_sent BOOLEAN DEFAULT FALSE;
ALTER TABLE sent_emails ADD COLUMN IF NOT EXISTS follow_up_sent_at TIMESTAMP WITH TIME ZONE;
ALTER TABLE sent_emails ADD COLUMN IF NOT EXISTS message_id TEXT;
ALTER TABLE sent_emails ADD COLUMN IF NOT EXISTS thread_id TEXT;

-- Add email field to leads table if not exists
ALTER TABLE leads ADD COLUMN IF NOT EXISTS email TEXT;

-- Create index for email status queries
CREATE INDEX IF NOT EXISTS idx_sent_emails_status ON sent_emails(email_status);
CREATE INDEX IF NOT EXISTS idx_sent_emails_reply ON sent_emails(reply_received);
CREATE INDEX IF NOT EXISTS idx_sent_emails_message_id ON sent_emails(message_id);

-- Email status values:
-- 'pending' - Generated but not sent
-- 'sent' - Email sent successfully
-- 'replied' - Recipient replied
-- 'follow_up_sent' - Follow-up email sent
-- 'bounced' - Email bounced
-- 'failed' - Failed to send

-- Query to see emails ready to send
-- SELECT se.id, se.subject, l.email, l.name, l.company_name
-- FROM sent_emails se
-- JOIN leads l ON se.lead_id = l.id
-- WHERE se.email_status = 'pending' AND l.email IS NOT NULL;

-- Query to see emails needing follow-up (sent 3+ days ago, no reply, no follow-up sent)
-- SELECT se.id, se.subject, l.email, l.name, l.company_name, se.email_sent_at
-- FROM sent_emails se
-- JOIN leads l ON se.lead_id = l.id
-- WHERE se.email_status = 'sent'
--   AND se.reply_received = FALSE
--   AND se.follow_up_sent = FALSE
--   AND se.email_sent_at < NOW() - INTERVAL '3 days';
