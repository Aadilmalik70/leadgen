// Lead Types

export interface Lead {
  id: number
  client_id: number
  name: string | null
  role: string | null
  company_name: string
  company_website: string
  email: string | null
  status: 'new' | 'processed' | 'error'
  industry: string | null
  employee_count: string | null
  revenue: string | null
  technologies: string | null
  linkedin: string | null
  seniority: string | null
  research_hook: string | null
  created_at: string
  updated_at?: string
}

export interface LeadFilters {
  status?: string
  search?: string
  industry?: string
}

export interface LeadImportResult {
  total_leads: number
  new_leads: number
  duplicates_skipped: number
  errors: number
  message: string
}

export interface LeadProcessRequest {
  client_id: number
  mode: 'single' | 'batch'
  lead_id?: number
  batch_size?: number
}
