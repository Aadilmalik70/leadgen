-- ============================================================
-- Headless B2B Lead Generation Agent - Database Schema
-- ============================================================
-- Run this script in your Supabase SQL Editor to set up the database

-- Create clients table
-- Stores configuration for each agent/client
CREATE TABLE IF NOT EXISTS clients (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  value_proposition TEXT NOT NULL,
  email_persona TEXT NOT NULL,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create leads table
-- Stores all leads that have been processed or attempted
CREATE TABLE IF NOT EXISTS leads (
  id SERIAL PRIMARY KEY,
  client_id INTEGER REFERENCES clients(id) ON DELETE CASCADE,
  name TEXT,
  role TEXT,
  company_name TEXT NOT NULL,
  company_website TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'new',
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create sent_emails table
-- Stores all generated emails and their personalization hooks
CREATE TABLE IF NOT EXISTS sent_emails (
  id SERIAL PRIMARY KEY,
  client_id INTEGER REFERENCES clients(id) ON DELETE CASCADE,
  lead_id INTEGER REFERENCES leads(id) ON DELETE CASCADE,
  subject TEXT NOT NULL,
  body TEXT NOT NULL,
  research_hook TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================
-- Indexes for Performance
-- ============================================================

CREATE INDEX IF NOT EXISTS idx_leads_client_id ON leads(client_id);
CREATE INDEX IF NOT EXISTS idx_leads_company_website ON leads(company_website);
CREATE INDEX IF NOT EXISTS idx_leads_status ON leads(status);
CREATE INDEX IF NOT EXISTS idx_sent_emails_lead_id ON sent_emails(lead_id);
CREATE INDEX IF NOT EXISTS idx_sent_emails_client_id ON sent_emails(client_id);

-- ============================================================
-- Sample Data
-- ============================================================

-- Insert a sample client
-- You can modify this or add your own after running the schema
INSERT INTO clients (name, value_proposition, email_persona)
VALUES (
  'Sample Client',
  'We help B2B SaaS companies automate their lead generation with AI-powered personalization, saving 10+ hours per week while increasing reply rates by 3x.',
  'You are a friendly, knowledgeable sales development representative. You write concise, personalized emails that focus on the prospect''s specific challenges. You avoid hype and focus on genuine value. Keep emails under 150 words and always include a clear, low-pressure call-to-action.'
)
ON CONFLICT DO NOTHING;

-- ============================================================
-- Helpful Queries
-- ============================================================

-- View all clients
-- SELECT * FROM clients;

-- View all leads for a specific client
-- SELECT * FROM leads WHERE client_id = 1 ORDER BY created_at DESC;

-- View all generated emails with lead info
-- SELECT
--   se.id,
--   l.name as lead_name,
--   l.company_name,
--   se.subject,
--   se.research_hook,
--   se.created_at
-- FROM sent_emails se
-- JOIN leads l ON se.lead_id = l.id
-- WHERE se.client_id = 1
-- ORDER BY se.created_at DESC;

-- Count leads by status
-- SELECT status, COUNT(*) as count
-- FROM leads
-- WHERE client_id = 1
-- GROUP BY status;

-- View error leads for troubleshooting
-- SELECT * FROM leads WHERE status = 'error' ORDER BY created_at DESC;

-- ============================================================
-- Maintenance Queries
-- ============================================================

-- Delete all leads and emails for a client (useful for testing)
-- DELETE FROM leads WHERE client_id = 1;
-- DELETE FROM sent_emails WHERE client_id = 1;

-- Reset a specific lead to retry processing
-- UPDATE leads SET status = 'new' WHERE id = 123;

-- ============================================================
-- Row Level Security (Optional)
-- ============================================================
-- Uncomment these if you want to add RLS for multi-tenant security

-- ALTER TABLE clients ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE leads ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE sent_emails ENABLE ROW LEVEL SECURITY;

-- Example RLS Policy (adjust based on your needs)
-- CREATE POLICY "Users can view their own client data"
--   ON clients FOR SELECT
--   USING (auth.uid() = user_id);  -- You'd need to add a user_id column
