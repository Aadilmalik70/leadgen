import apiClient from '@/lib/axios'
import type { Lead, LeadFilters, LeadImportResult, LeadProcessRequest } from '@/types/lead.types'
import type { PaginationParams } from '@/types/api.types'

export const leadsService = {
  // Get leads with filters and pagination
  getLeads: async (
    clientId: number,
    filters: LeadFilters = {},
    pagination: PaginationParams = {}
  ): Promise<Lead[]> => {
    const { data } = await apiClient.get('/leads', {
      params: {
        client_id: clientId,
        ...filters,
        ...pagination,
      },
    })
    return data
  },

  // Get single lead
  getLead: async (leadId: number, clientId: number): Promise<Lead> => {
    const { data } = await apiClient.get(`/leads/${leadId}`, {
      params: { client_id: clientId },
    })
    return data
  },

  // Upload CSV
  uploadCSV: async (file: File, clientId: number): Promise<LeadImportResult> => {
    const formData = new FormData()
    formData.append('file', file)

    const { data } = await apiClient.post('/leads/upload-csv', formData, {
      params: { client_id: clientId },
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return data
  },

  // Process leads (batch or single)
  processLeads: async (request: LeadProcessRequest): Promise<any> => {
    const { data } = await apiClient.post('/leads/process', request)
    return data
  },

  // Delete lead
  deleteLead: async (leadId: number, clientId: number): Promise<void> => {
    await apiClient.delete(`/leads/${leadId}`, {
      params: { client_id: clientId },
    })
  },

  // Update lead email
  updateLeadEmail: async (
    leadId: number,
    clientId: number,
    newEmail: string
  ): Promise<Lead> => {
    const { data } = await apiClient.put(`/leads/${leadId}/email`, null, {
      params: { client_id: clientId, new_email: newEmail },
    })
    return data
  },
}
