// Common API Response Types

export interface PaginationParams {
  skip?: number
  limit?: number
}

export interface ApiError {
  detail: string
  status?: number
}

export interface HealthResponse {
  status: string
  version: string
  database_connected: boolean
  timestamp: string
}

export interface EmailStats {
  total_emails: number
  pending_count: number
  sent_count: number
  replied_count: number
  failed_count: number
  reply_rate: number
}

export interface PreflightResponse {
  ready: boolean
  checks: {
    database_schema: boolean
    lead_emails: boolean
    email_credentials: boolean
    email_placeholders: boolean
    pending_emails: boolean
  }
  warnings: string[]
  errors: string[]
}
