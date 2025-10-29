import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { emailsService } from '@/services/emails.service'
import { toast } from 'react-hot-toast'
import type { Email, EmailFilters } from '@/types/email.types'
import type { PaginationParams } from '@/types/api.types'

// Get emails with filters and pagination
export const useEmails = (
  clientId: number,
  filters: EmailFilters = {},
  pagination: PaginationParams = { skip: 0, limit: 100 }
) => {
  return useQuery({
    queryKey: ['emails', clientId, filters, pagination],
    queryFn: () => emailsService.getEmails(clientId, filters, pagination),
    staleTime: 30000,
  })
}

// Get single email
export const useEmail = (emailId: number, clientId: number, enabled: boolean = true) => {
  return useQuery({
    queryKey: ['emails', emailId, clientId],
    queryFn: () => emailsService.getEmail(emailId, clientId),
    enabled,
  })
}

// Regenerate email mutation
export const useRegenerateEmail = () => {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({ emailId, clientId }: { emailId: number; clientId: number }) =>
      emailsService.regenerateEmail(emailId, clientId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['emails'] })
      toast.success('Email regenerated successfully')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to regenerate email')
    },
  })
}

// Update email status mutation
export const useUpdateEmailStatus = () => {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      emailId,
      clientId,
      status,
    }: {
      emailId: number
      clientId: number
      status: string
    }) => emailsService.updateEmailStatus(emailId, clientId, status),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['emails'] })
      toast.success('Email status updated')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to update email status')
    },
  })
}

// Delete email mutation
export const useDeleteEmail = () => {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({ emailId, clientId }: { emailId: number; clientId: number }) =>
      emailsService.deleteEmail(emailId, clientId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['emails'] })
      toast.success('Email deleted successfully')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to delete email')
    },
  })
}
