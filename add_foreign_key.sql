-- Add missing foreign key constraint between sent_emails and leads
-- This will allow PostgREST to use the automatic join syntax: leads!inner(...)

-- Add foreign key constraint from sent_emails.lead_id to leads.id
ALTER TABLE sent_emails
ADD CONSTRAINT fk_sent_emails_lead
FOREIGN KEY (lead_id)
REFERENCES leads(id)
ON DELETE CASCADE;

-- Verify the constraint was added
SELECT
    tc.constraint_name,
    tc.table_name,
    kcu.column_name,
    ccu.table_name AS foreign_table_name,
    ccu.column_name AS foreign_column_name
FROM information_schema.table_constraints AS tc
JOIN information_schema.key_column_usage AS kcu
    ON tc.constraint_name = kcu.constraint_name
    AND tc.table_schema = kcu.table_schema
JOIN information_schema.constraint_column_usage AS ccu
    ON ccu.constraint_name = tc.constraint_name
    AND ccu.table_schema = tc.table_schema
WHERE tc.constraint_type = 'FOREIGN KEY'
    AND tc.table_name = 'sent_emails';
