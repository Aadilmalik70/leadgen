import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { leadsService } from '@/services/leads.service'
import { toast } from 'react-hot-toast'
import type { Lead, LeadFilters, LeadImportResult, LeadProcessRequest } from '@/types/lead.types'
import type { PaginationParams } from '@/types/api.types'

// Get leads with filters and pagination
export const useLeads = (
  clientId: number,
  filters: LeadFilters = {},
  pagination: PaginationParams = { skip: 0, limit: 100 }
) => {
  return useQuery({
    queryKey: ['leads', clientId, filters, pagination],
    queryFn: () => leadsService.getLeads(clientId, filters, pagination),
    staleTime: 30000, // 30 seconds
  })
}

// Get single lead
export const useLead = (leadId: number, clientId: number, enabled: boolean = true) => {
  return useQuery({
    queryKey: ['leads', leadId, clientId],
    queryFn: () => leadsService.getLead(leadId, clientId),
    enabled,
  })
}

// Upload CSV mutation
export const useUploadLeads = () => {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({ file, clientId }: { file: File; clientId: number }) =>
      leadsService.uploadCSV(file, clientId),
    onSuccess: (data: LeadImportResult) => {
      queryClient.invalidateQueries({ queryKey: ['leads'] })
      toast.success(
        `Imported ${data.total_leads} leads (${data.new_leads} new, ${data.duplicates_skipped} duplicates skipped)`
      )
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to upload CSV')
    },
  })
}

// Process leads mutation
export const useProcessLeads = () => {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (request: LeadProcessRequest) => leadsService.processLeads(request),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['leads'] })
      toast.success('Leads processed successfully')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to process leads')
    },
  })
}

// Delete lead mutation
export const useDeleteLead = () => {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({ leadId, clientId }: { leadId: number; clientId: number }) =>
      leadsService.deleteLead(leadId, clientId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['leads'] })
      toast.success('Lead deleted successfully')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to delete lead')
    },
  })
}

// Update lead email mutation
export const useUpdateLeadEmail = () => {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      leadId,
      clientId,
      newEmail,
    }: {
      leadId: number
      clientId: number
      newEmail: string
    }) => leadsService.updateLeadEmail(leadId, clientId, newEmail),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['leads'] })
      toast.success('Lead email updated successfully')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to update lead email')
    },
  })
}
