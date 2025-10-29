import React, { useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { format } from 'date-fns'
import {
  ArrowLeft,
  Mail,
  Globe,
  Building2,
  User,
  Briefcase,
  Calendar,
  Edit2,
  Trash2,
  RefreshCw,
  ExternalLink,
  CheckCircle,
  Clock,
  AlertCircle,
  MessageSquare,
} from 'lucide-react'
import { useLead, useUpdateLeadEmail, useDeleteLead } from '@/hooks/useLeads'
import { useEmails, useRegenerateEmail, useDeleteEmail } from '@/hooks/useEmails'
import { useAuthStore } from '@/stores/authStore'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Badge } from '@/components/ui/Badge'
import type { Lead } from '@/types/lead.types'

export const LeadDetail = () => {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const leadId = Number(id)
  const clientId = useAuthStore((state) => state.clientId)

  // State
  const [isEditingEmail, setIsEditingEmail] = useState(false)
  const [newEmail, setNewEmail] = useState('')

  // Fetch lead data
  const { data: lead, isLoading, error, refetch } = useLead(leadId, clientId)

  // Fetch emails for this lead
  const { data: emails = [] } = useEmails(clientId, { lead_id: leadId })

  // Mutations
  const updateEmailMutation = useUpdateLeadEmail()
  const deleteMutation = useDeleteLead()
  const regenerateEmailMutation = useRegenerateEmail()
  const deleteEmailMutation = useDeleteEmail()

  // Handlers
  const handleUpdateEmail = () => {
    if (!newEmail || !lead) return

    updateEmailMutation.mutate(
      { leadId: lead.id, clientId, newEmail },
      {
        onSuccess: () => {
          setIsEditingEmail(false)
          setNewEmail('')
          refetch()
        },
      }
    )
  }

  const handleDeleteLead = () => {
    if (!lead) return
    if (window.confirm('Are you sure you want to delete this lead?')) {
      deleteMutation.mutate(
        { leadId: lead.id, clientId },
        {
          onSuccess: () => {
            navigate('/leads')
          },
        }
      )
    }
  }

  const handleRegenerateEmail = (emailId: number) => {
    regenerateEmailMutation.mutate({ emailId, clientId })
  }

  const handleDeleteEmail = (emailId: number) => {
    if (window.confirm('Are you sure you want to delete this email?')) {
      deleteEmailMutation.mutate({ emailId, clientId })
    }
  }

  // Loading and error states
  if (isLoading) {
    return (
      <div className="p-8">
        <div className="text-center py-12">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
          <p className="mt-4 text-muted-foreground">Loading lead details...</p>
        </div>
      </div>
    )
  }

  if (error || !lead) {
    return (
      <div className="p-8">
        <Button variant="ghost" onClick={() => navigate('/leads')} className="mb-4">
          <ArrowLeft className="w-4 h-4 mr-2" />
          Back to Leads
        </Button>
        <Card>
          <CardContent className="py-12">
            <div className="text-center">
              <AlertCircle className="w-12 h-12 mx-auto mb-4 text-destructive" />
              <p className="text-lg font-medium">Lead not found</p>
              <Button variant="outline" onClick={() => navigate('/leads')} className="mt-4">
                Return to Leads
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  const statusVariant = {
    new: 'default' as const,
    processed: 'success' as const,
    error: 'error' as const,
  }

  return (
    <div className="p-8 max-w-7xl mx-auto">
      {/* Header */}
      <div className="mb-6">
        <Button variant="ghost" onClick={() => navigate('/leads')} className="mb-4">
          <ArrowLeft className="w-4 h-4 mr-2" />
          Back to Leads
        </Button>
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold">{lead.name || 'Unknown Contact'}</h1>
            <p className="text-muted-foreground mt-1">{lead.company_name}</p>
          </div>
          <div className="flex gap-2">
            <Button variant="outline" onClick={() => refetch()}>
              <RefreshCw className="w-4 h-4 mr-2" />
              Refresh
            </Button>
            <Button variant="destructive" onClick={handleDeleteLead}>
              <Trash2 className="w-4 h-4 mr-2" />
              Delete Lead
            </Button>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Content - Left Column */}
        <div className="lg:col-span-2 space-y-6">
          {/* Lead Info Card */}
          <Card>
            <CardHeader>
              <CardTitle>Lead Information</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {/* Name */}
                <div className="flex items-center">
                  <User className="w-5 h-5 mr-3 text-muted-foreground" />
                  <div className="flex-1">
                    <p className="text-sm text-muted-foreground">Name</p>
                    <p className="font-medium">{lead.name || '—'}</p>
                  </div>
                </div>

                {/* Company */}
                <div className="flex items-center">
                  <Building2 className="w-5 h-5 mr-3 text-muted-foreground" />
                  <div className="flex-1">
                    <p className="text-sm text-muted-foreground">Company</p>
                    <p className="font-medium">{lead.company_name}</p>
                  </div>
                </div>

                {/* Role */}
                <div className="flex items-center">
                  <Briefcase className="w-5 h-5 mr-3 text-muted-foreground" />
                  <div className="flex-1">
                    <p className="text-sm text-muted-foreground">Role</p>
                    <p className="font-medium">{lead.role || '—'}</p>
                  </div>
                </div>

                {/* Email */}
                <div className="flex items-center">
                  <Mail className="w-5 h-5 mr-3 text-muted-foreground" />
                  <div className="flex-1">
                    <p className="text-sm text-muted-foreground">Email</p>
                    {isEditingEmail ? (
                      <div className="flex gap-2 mt-1">
                        <Input
                          type="email"
                          value={newEmail}
                          onChange={(e) => setNewEmail(e.target.value)}
                          placeholder="Enter new email"
                          className="flex-1"
                        />
                        <Button size="sm" onClick={handleUpdateEmail}>
                          Save
                        </Button>
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => {
                            setIsEditingEmail(false)
                            setNewEmail('')
                          }}
                        >
                          Cancel
                        </Button>
                      </div>
                    ) : (
                      <div className="flex items-center gap-2">
                        <p className="font-medium">{lead.email || '—'}</p>
                        {lead.email && (
                          <Button
                            size="sm"
                            variant="ghost"
                            onClick={() => {
                              setIsEditingEmail(true)
                              setNewEmail(lead.email || '')
                            }}
                          >
                            <Edit2 className="w-3 h-3" />
                          </Button>
                        )}
                      </div>
                    )}
                  </div>
                </div>

                {/* Website */}
                <div className="flex items-center">
                  <Globe className="w-5 h-5 mr-3 text-muted-foreground" />
                  <div className="flex-1">
                    <p className="text-sm text-muted-foreground">Website</p>
                    <a
                      href={lead.company_website}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="font-medium text-primary hover:underline flex items-center gap-1"
                    >
                      {lead.company_website}
                      <ExternalLink className="w-3 h-3" />
                    </a>
                  </div>
                </div>

                {/* Status */}
                <div className="flex items-center">
                  <Clock className="w-5 h-5 mr-3 text-muted-foreground" />
                  <div className="flex-1">
                    <p className="text-sm text-muted-foreground">Status</p>
                    <Badge variant={statusVariant[lead.status]}>{lead.status}</Badge>
                  </div>
                </div>

                {/* Dates */}
                <div className="grid grid-cols-2 gap-4 pt-4 border-t">
                  <div>
                    <p className="text-sm text-muted-foreground">Created</p>
                    <p className="font-medium">
                      {format(new Date(lead.created_at), 'MMM d, yyyy')}
                    </p>
                  </div>
                  {lead.updated_at && (
                    <div>
                      <p className="text-sm text-muted-foreground">Updated</p>
                      <p className="font-medium">
                        {format(new Date(lead.updated_at), 'MMM d, yyyy')}
                      </p>
                    </div>
                  )}
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Enrichment Data */}
          {(lead.industry ||
            lead.employee_count ||
            lead.revenue ||
            lead.technologies ||
            lead.linkedin ||
            lead.seniority) && (
            <Card>
              <CardHeader>
                <CardTitle>Enrichment Data</CardTitle>
                <CardDescription>Additional company and contact information</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 gap-4">
                  {lead.industry && (
                    <div>
                      <p className="text-sm text-muted-foreground">Industry</p>
                      <p className="font-medium">{lead.industry}</p>
                    </div>
                  )}
                  {lead.employee_count && (
                    <div>
                      <p className="text-sm text-muted-foreground">Company Size</p>
                      <p className="font-medium">{lead.employee_count}</p>
                    </div>
                  )}
                  {lead.revenue && (
                    <div>
                      <p className="text-sm text-muted-foreground">Revenue</p>
                      <p className="font-medium">{lead.revenue}</p>
                    </div>
                  )}
                  {lead.seniority && (
                    <div>
                      <p className="text-sm text-muted-foreground">Seniority</p>
                      <p className="font-medium">{lead.seniority}</p>
                    </div>
                  )}
                  {lead.technologies && (
                    <div className="col-span-2">
                      <p className="text-sm text-muted-foreground">Technologies</p>
                      <p className="font-medium">{lead.technologies}</p>
                    </div>
                  )}
                  {lead.linkedin && (
                    <div className="col-span-2">
                      <p className="text-sm text-muted-foreground">LinkedIn</p>
                      <a
                        href={lead.linkedin}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-primary hover:underline flex items-center gap-1"
                      >
                        {lead.linkedin}
                        <ExternalLink className="w-3 h-3" />
                      </a>
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          )}

          {/* Generated Emails */}
          <Card>
            <CardHeader>
              <CardTitle>Generated Emails ({emails.length})</CardTitle>
              <CardDescription>Email history for this lead</CardDescription>
            </CardHeader>
            <CardContent>
              {emails.length === 0 ? (
                <div className="text-center py-8">
                  <Mail className="w-12 h-12 mx-auto mb-3 text-muted-foreground" />
                  <p className="text-muted-foreground">No emails generated yet</p>
                </div>
              ) : (
                <div className="space-y-4">
                  {emails.map((email) => (
                    <div
                      key={email.id}
                      className="border border-border rounded-lg p-4 hover:bg-muted/50 transition"
                    >
                      <div className="flex items-start justify-between mb-2">
                        <div className="flex-1">
                          <h4 className="font-medium mb-1">{email.subject}</h4>
                          <p className="text-sm text-muted-foreground line-clamp-2">
                            {email.body}
                          </p>
                        </div>
                        <Badge
                          variant={
                            email.email_status === 'sent'
                              ? 'default'
                              : email.email_status === 'failed'
                              ? 'error'
                              : 'secondary'
                          }
                        >
                          {email.email_status}
                        </Badge>
                      </div>

                      <div className="flex items-center justify-between text-sm text-muted-foreground mt-3 pt-3 border-t">
                        <div className="flex items-center gap-4">
                          <span>
                            Created: {format(new Date(email.created_at), 'MMM d, yyyy HH:mm')}
                          </span>
                          {email.email_sent_at && (
                            <span className="flex items-center gap-1">
                              <CheckCircle className="w-3 h-3" />
                              Sent: {format(new Date(email.email_sent_at), 'MMM d, HH:mm')}
                            </span>
                          )}
                          {email.reply_received && (
                            <span className="flex items-center gap-1 text-green-600">
                              <MessageSquare className="w-3 h-3" />
                              Reply received
                            </span>
                          )}
                        </div>

                        <div className="flex gap-2">
                          <Button
                            size="sm"
                            variant="ghost"
                            onClick={() => handleRegenerateEmail(email.id)}
                            title="Regenerate"
                          >
                            <RefreshCw className="w-3 h-3" />
                          </Button>
                          <Button
                            size="sm"
                            variant="ghost"
                            onClick={() => handleDeleteEmail(email.id)}
                            title="Delete"
                          >
                            <Trash2 className="w-3 h-3 text-destructive" />
                          </Button>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Sidebar - Right Column */}
        <div className="space-y-6">
          {/* Quick Stats */}
          <Card>
            <CardHeader>
              <CardTitle>Quick Stats</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-sm text-muted-foreground">Total Emails</span>
                  <span className="font-medium">{emails.length}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-muted-foreground">Sent</span>
                  <span className="font-medium">
                    {emails.filter((e) => e.email_status === 'sent').length}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-muted-foreground">Replies</span>
                  <span className="font-medium">
                    {emails.filter((e) => e.reply_received).length}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-muted-foreground">Reply Rate</span>
                  <span className="font-medium">
                    {emails.length > 0
                      ? `${((emails.filter((e) => e.reply_received).length / emails.length) * 100).toFixed(1)}%`
                      : '0%'}
                  </span>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Research Hook */}
          {lead.research_hook && (
            <Card>
              <CardHeader>
                <CardTitle>Research Hook</CardTitle>
                <CardDescription>Website content summary</CardDescription>
              </CardHeader>
              <CardContent>
                <p className="text-sm whitespace-pre-wrap">{lead.research_hook}</p>
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </div>
  )
}
