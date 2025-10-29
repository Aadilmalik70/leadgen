import apiClient from '@/lib/axios'
import type { Email, EmailFilters } from '@/types/email.types'
import type { EmailStats, PaginationParams } from '@/types/api.types'

export const emailsService = {
  // Get emails with filters
  getEmails: async (
    clientId: number,
    filters: EmailFilters = {},
    pagination: PaginationParams = {}
  ): Promise<Email[]> => {
    const { data } = await apiClient.get('/emails', {
      params: {
        client_id: clientId,
        ...filters,
        ...pagination,
      },
    })
    return data
  },

  // Get single email
  getEmail: async (emailId: number, clientId: number): Promise<Email> => {
    const { data} = await apiClient.get(`/emails/${emailId}`, {
      params: { client_id: clientId },
    })
    return data
  },

  // Get email stats
  getEmailStats: async (clientId: number): Promise<EmailStats> => {
    const { data } = await apiClient.get('/emails/stats', {
      params: { client_id: clientId },
    })
    return data
  },

  // Regenerate email
  regenerateEmail: async (
    emailId: number,
    clientId: number,
    newSubject?: string
  ): Promise<Email> => {
    const { data } = await apiClient.post(`/emails/${emailId}/regenerate`, null, {
      params: { client_id: clientId, new_subject: newSubject },
    })
    return data
  },

  // Update email status
  updateEmailStatus: async (
    emailId: number,
    clientId: number,
    status: string
  ): Promise<Email> => {
    const { data } = await apiClient.put(`/emails/${emailId}/status`, null, {
      params: { client_id: clientId, status },
    })
    return data
  },

  // Delete email
  deleteEmail: async (emailId: number, clientId: number): Promise<void> => {
    await apiClient.delete(`/emails/${emailId}`, {
      params: { client_id: clientId },
    })
  },
}
