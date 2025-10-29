import apiClient from '@/lib/axios'
import type {
  SendEmailsRequest,
  SendEmailsResponse,
  CheckRepliesRequest,
  CheckRepliesResponse,
  SendFollowupsRequest,
  SendFollowupsResponse,
  AutomationCycleRequest,
  AutomationCycleResponse,
} from '@/types/automation.types'

export const automationService = {
  // Send emails in batch
  sendEmails: async (request: SendEmailsRequest): Promise<SendEmailsResponse> => {
    const { data } = await apiClient.post('/automation/send', request)
    return data
  },

  // Check replies
  checkReplies: async (request: CheckRepliesRequest): Promise<CheckRepliesResponse> => {
    const { data } = await apiClient.post('/automation/check-replies', request)
    return data
  },

  // Send follow-ups
  sendFollowups: async (request: SendFollowupsRequest): Promise<SendFollowupsResponse> => {
    const { data } = await apiClient.post('/automation/send-followups', request)
    return data
  },

  // Run automation cycle
  runAutomationCycle: async (request: AutomationCycleRequest): Promise<AutomationCycleResponse> => {
    const { data } = await apiClient.post('/automation/run-cycle', null, {
      params: request,
    })
    return data
  },
}
