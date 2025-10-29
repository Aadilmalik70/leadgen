import React, { useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { format } from 'date-fns'
import {
  ArrowLeft,
  Mail,
  Send,
  RefreshCw,
  Trash2,
  Save,
  X,
  Building2,
  User,
  Calendar,
  CheckCircle,
  MessageSquare,
  ExternalLink,
} from 'lucide-react'
import { useEmail, useRegenerateEmail, useDeleteEmail, useUpdateEmailStatus } from '@/hooks/useEmails'
import { useAuthStore } from '@/stores/authStore'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Badge } from '@/components/ui/Badge'

export const EmailDetail = () => {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const emailId = Number(id)
  const clientId = useAuthStore((state) => state.clientId)

  // State
  const [isEditing, setIsEditing] = useState(false)
  const [editedSubject, setEditedSubject] = useState('')
  const [editedBody, setEditedBody] = useState('')

  // Fetch email data
  const { data: email, isLoading, error, refetch } = useEmail(emailId, clientId)

  // Mutations
  const regenerateMutation = useRegenerateEmail()
  const deleteMutation = useDeleteEmail()
  const updateStatusMutation = useUpdateEmailStatus()

  // Initialize edit state when email loads
  React.useEffect(() => {
    if (email && !editedSubject && !editedBody) {
      setEditedSubject(email.subject)
      setEditedBody(email.body)
    }
  }, [email])

  // Handlers
  const handleStartEditing = () => {
    if (!email) return
    setEditedSubject(email.subject)
    setEditedBody(email.body)
    setIsEditing(true)
  }

  const handleCancelEditing = () => {
    if (!email) return
    setEditedSubject(email.subject)
    setEditedBody(email.body)
    setIsEditing(false)
  }

  const handleSaveChanges = () => {
    // TODO: Implement save email changes API
    console.log('Save changes:', { subject: editedSubject, body: editedBody })
    setIsEditing(false)
    // For now, just toggle editing mode
    // In production, you'd call an API to update the email
  }

  const handleSendEmail = () => {
    if (!email) return
    if (window.confirm('Send this email now?')) {
      updateStatusMutation.mutate(
        { emailId: email.id, clientId, status: 'sent' },
        {
          onSuccess: () => {
            refetch()
          },
        }
      )
    }
  }

  const handleRegenerateEmail = () => {
    if (!email) return
    if (window.confirm('Regenerate email content? Current content will be replaced.')) {
      regenerateMutation.mutate(
        { emailId: email.id, clientId },
        {
          onSuccess: () => {
            refetch()
          },
        }
      )
    }
  }

  const handleDeleteEmail = () => {
    if (!email) return
    if (window.confirm('Are you sure you want to delete this email?')) {
      deleteMutation.mutate(
        { emailId: email.id, clientId },
        {
          onSuccess: () => {
            navigate('/emails')
          },
        }
      )
    }
  }

  // Loading and error states
  if (isLoading) {
    return (
      <div className="p-8">
        <div className="text-center py-12">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
          <p className="mt-4 text-muted-foreground">Loading email details...</p>
        </div>
      </div>
    )
  }

  if (error || !email) {
    return (
      <div className="p-8">
        <Button variant="ghost" onClick={() => navigate('/emails')} className="mb-4">
          <ArrowLeft className="w-4 h-4 mr-2" />
          Back to Emails
        </Button>
        <Card>
          <CardContent className="py-12">
            <div className="text-center">
              <Mail className="w-12 h-12 mx-auto mb-4 text-destructive" />
              <p className="text-lg font-medium">Email not found</p>
              <Button variant="outline" onClick={() => navigate('/emails')} className="mt-4">
                Return to Emails
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  const statusVariant = {
    pending: 'secondary' as const,
    sent: 'default' as const,
    replied: 'success' as const,
    failed: 'error' as const,
    bounced: 'warning' as const,
  }

  return (
    <div className="p-8 max-w-7xl mx-auto">
      {/* Header */}
      <div className="mb-6">
        <Button variant="ghost" onClick={() => navigate('/emails')} className="mb-4">
          <ArrowLeft className="w-4 h-4 mr-2" />
          Back to Emails
        </Button>
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold">Email Details</h1>
            <p className="text-muted-foreground mt-1">
              {email.leads?.company_name} - {email.leads?.name || 'Unknown Contact'}
            </p>
          </div>
          <div className="flex gap-2">
            {email.email_status === 'pending' && (
              <Button onClick={handleSendEmail}>
                <Send className="w-4 h-4 mr-2" />
                Send Now
              </Button>
            )}
            <Button variant="outline" onClick={handleRegenerateEmail}>
              <RefreshCw className="w-4 h-4 mr-2" />
              Regenerate
            </Button>
            <Button variant="destructive" onClick={handleDeleteEmail}>
              <Trash2 className="w-4 h-4 mr-2" />
              Delete
            </Button>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Content - Left Column */}
        <div className="lg:col-span-2 space-y-6">
          {/* Email Header */}
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle>Lead Information</CardTitle>
                <Badge variant={statusVariant[email.email_status]}>{email.email_status}</Badge>
              </div>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div className="flex items-center">
                  <User className="w-5 h-5 mr-3 text-muted-foreground" />
                  <div>
                    <p className="text-sm text-muted-foreground">Contact</p>
                    <p className="font-medium">{email.leads?.name || '—'}</p>
                  </div>
                </div>
                <div className="flex items-center">
                  <Building2 className="w-5 h-5 mr-3 text-muted-foreground" />
                  <div>
                    <p className="text-sm text-muted-foreground">Company</p>
                    <p className="font-medium">{email.leads?.company_name}</p>
                  </div>
                </div>
                <div className="flex items-center">
                  <Mail className="w-5 h-5 mr-3 text-muted-foreground" />
                  <div>
                    <p className="text-sm text-muted-foreground">Email</p>
                    <a
                      href={`mailto:${email.leads?.email}`}
                      className="font-medium text-primary hover:underline"
                    >
                      {email.leads?.email || '—'}
                    </a>
                  </div>
                </div>
                {email.leads?.id && (
                  <div className="pt-2">
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => navigate(`/leads/${email.leads?.id}`)}
                    >
                      <ExternalLink className="w-3 h-3 mr-2" />
                      View Lead Details
                    </Button>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>

          {/* Email Composer */}
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle>Email Content</CardTitle>
                {!isEditing && email.email_status === 'pending' && (
                  <Button variant="outline" size="sm" onClick={handleStartEditing}>
                    Edit Email
                  </Button>
                )}
              </div>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {/* Subject */}
                <div>
                  <label className="block text-sm font-medium mb-2">Subject</label>
                  {isEditing ? (
                    <Input
                      value={editedSubject}
                      onChange={(e) => setEditedSubject(e.target.value)}
                      placeholder="Email subject"
                    />
                  ) : (
                    <p className="font-medium p-3 bg-muted rounded-md">{email.subject}</p>
                  )}
                </div>

                {/* Body */}
                <div>
                  <label className="block text-sm font-medium mb-2">Body</label>
                  {isEditing ? (
                    <textarea
                      value={editedBody}
                      onChange={(e) => setEditedBody(e.target.value)}
                      rows={12}
                      className="w-full p-3 border border-input rounded-md bg-background resize-y"
                      placeholder="Email body"
                    />
                  ) : (
                    <div className="p-4 bg-muted rounded-md whitespace-pre-wrap">
                      {email.body}
                    </div>
                  )}
                </div>

                {/* Edit Actions */}
                {isEditing && (
                  <div className="flex gap-2 pt-2">
                    <Button onClick={handleSaveChanges}>
                      <Save className="w-4 h-4 mr-2" />
                      Save Changes
                    </Button>
                    <Button variant="outline" onClick={handleCancelEditing}>
                      <X className="w-4 h-4 mr-2" />
                      Cancel
                    </Button>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>

          {/* Research Hook */}
          {email.research_hook && (
            <Card>
              <CardHeader>
                <CardTitle>Research Hook</CardTitle>
                <CardDescription>Content used to personalize this email</CardDescription>
              </CardHeader>
              <CardContent>
                <p className="text-sm whitespace-pre-wrap">{email.research_hook}</p>
              </CardContent>
            </Card>
          )}

          {/* Reply Thread */}
          {email.reply_received && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <MessageSquare className="w-5 h-5 text-green-600" />
                  Reply Received
                </CardTitle>
                <CardDescription>
                  Response received on{' '}
                  {email.reply_received_at &&
                    format(new Date(email.reply_received_at), 'MMMM d, yyyy HH:mm')}
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium text-green-900">
                        Reply from {email.leads?.email}
                      </span>
                      <span className="text-xs text-green-700">
                        {email.reply_received_at &&
                          format(new Date(email.reply_received_at), 'MMM d, HH:mm')}
                      </span>
                    </div>
                    <p className="text-sm text-green-900">
                      Reply content would be displayed here (requires email tracking integration)
                    </p>
                  </div>

                  <Button
                    variant="outline"
                    onClick={() => window.open(`mailto:${email.leads?.email}`, '_blank')}
                  >
                    <Mail className="w-4 h-4 mr-2" />
                    Reply in Email Client
                  </Button>
                </div>
              </CardContent>
            </Card>
          )}
        </div>

        {/* Sidebar - Right Column */}
        <div className="space-y-6">
          {/* Metadata */}
          <Card>
            <CardHeader>
              <CardTitle>Email Metadata</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div>
                  <p className="text-sm text-muted-foreground">Created</p>
                  <p className="font-medium">
                    {format(new Date(email.created_at), 'MMM d, yyyy HH:mm')}
                  </p>
                </div>
                {email.updated_at && (
                  <div>
                    <p className="text-sm text-muted-foreground">Last Updated</p>
                    <p className="font-medium">
                      {format(new Date(email.updated_at), 'MMM d, yyyy HH:mm')}
                    </p>
                  </div>
                )}
                {email.email_sent_at && (
                  <div>
                    <p className="text-sm text-muted-foreground">Sent</p>
                    <p className="font-medium flex items-center gap-1">
                      <CheckCircle className="w-4 h-4 text-green-600" />
                      {format(new Date(email.email_sent_at), 'MMM d, yyyy HH:mm')}
                    </p>
                  </div>
                )}
                {email.reply_received && email.reply_received_at && (
                  <div>
                    <p className="text-sm text-muted-foreground">Reply Received</p>
                    <p className="font-medium flex items-center gap-1">
                      <MessageSquare className="w-4 h-4 text-green-600" />
                      {format(new Date(email.reply_received_at), 'MMM d, yyyy HH:mm')}
                    </p>
                  </div>
                )}
                {email.follow_up_sent && email.follow_up_sent_at && (
                  <div>
                    <p className="text-sm text-muted-foreground">Follow-up Sent</p>
                    <p className="font-medium">
                      {format(new Date(email.follow_up_sent_at), 'MMM d, yyyy HH:mm')}
                    </p>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>

          {/* Send Configuration */}
          {email.email_status === 'pending' && (
            <Card>
              <CardHeader>
                <CardTitle>Send Configuration</CardTitle>
                <CardDescription>Configure how this email will be sent</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  <Button className="w-full" onClick={handleSendEmail}>
                    <Send className="w-4 h-4 mr-2" />
                    Send Immediately
                  </Button>
                  <Button variant="outline" className="w-full" disabled>
                    <Calendar className="w-4 h-4 mr-2" />
                    Schedule for Later
                  </Button>
                  <p className="text-xs text-muted-foreground text-center">
                    Scheduled sending coming soon
                  </p>
                </div>
              </CardContent>
            </Card>
          )}

          {/* Email Stats */}
          <Card>
            <CardHeader>
              <CardTitle>Email Status</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-sm text-muted-foreground">Status</span>
                  <Badge variant={statusVariant[email.email_status]}>{email.email_status}</Badge>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-muted-foreground">Reply Received</span>
                  <span className="font-medium">
                    {email.reply_received ? (
                      <CheckCircle className="w-4 h-4 text-green-600" />
                    ) : (
                      '—'
                    )}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-muted-foreground">Follow-up Sent</span>
                  <span className="font-medium">
                    {email.follow_up_sent ? (
                      <CheckCircle className="w-4 h-4 text-green-600" />
                    ) : (
                      '—'
                    )}
                  </span>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
