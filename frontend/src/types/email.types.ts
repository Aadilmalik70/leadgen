// Email Types

import type { Lead } from './lead.types'

export interface Email {
  id: number
  client_id: number
  lead_id: number
  subject: string
  body: string
  research_hook: string | null
  email_status: 'pending' | 'sent' | 'failed' | 'bounced'
  email_sent_at: string | null
  reply_received: boolean
  reply_received_at: string | null
  follow_up_sent: boolean
  follow_up_sent_at: string | null
  created_at: string
  updated_at?: string
  leads?: Lead // Nested lead data
}

export interface EmailFilters {
  status?: string
  lead_id?: number
  has_reply?: boolean
}
