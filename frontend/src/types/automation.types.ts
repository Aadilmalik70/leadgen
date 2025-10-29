// Automation Types

export interface SendEmailsRequest {
  client_id: number
  batch_size: number
  delay_seconds: number
  run_in_background: boolean
}

export interface SendEmailsResponse {
  status: 'queued' | 'completed'
  sent_count?: number
  failed_count?: number
  skipped_count?: number
  results?: Array<{
    email_id: number
    status: 'sent' | 'failed' | 'skipped'
    sent_to?: string
    sent_at?: string
    error?: string
  }>
  message?: string
  client_id?: number
}

export interface CheckRepliesRequest {
  client_id: number
  since_days: number
}

export interface CheckRepliesResponse {
  client_id: number
  replies_found: number
  results: Array<{
    email_id?: number
    from?: string
    subject?: string
    replied_at?: string
    body_preview?: string
    error?: string
    status?: string
  }>
}

export interface SendFollowupsRequest {
  client_id: number
  days_since_sent: number
  batch_size: number
}

export interface SendFollowupsResponse {
  client_id: number
  followups_sent: number
  results: Array<{
    email_id: number
    status: 'sent' | 'failed' | 'error'
    sent_to?: string
    sent_at?: string
    error?: string
  }>
}

export interface AutomationCycleRequest {
  client_id: number
  send_count: number
  check_replies: boolean
  send_followups: boolean
  delay_seconds: number
  run_in_background: boolean
}

export interface AutomationCycleResponse {
  client_id: number
  started_at: string
  completed_at: string
  operations: {
    send?: {
      count: number
      sent: number
      failed: number
      results: any[]
    }
    replies?: {
      count: number
      results: any[]
    }
    followups?: {
      count: number
      sent: number
      results: any[]
    }
  }
}
