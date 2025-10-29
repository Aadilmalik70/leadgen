import React, { useState, useMemo } from 'react'
import { useSearchParams, useNavigate } from 'react-router-dom'
import {
  useReactTable,
  getCoreRowModel,
  getSortedRowModel,
  flexRender,
  type ColumnDef,
  type SortingState,
} from '@tanstack/react-table'
import { format } from 'date-fns'
import {
  Mail,
  Trash2,
  Eye,
  Send,
  RefreshCw,
  X,
  CheckCircle,
  Clock,
  AlertCircle,
  MessageSquare,
  ExternalLink,
} from 'lucide-react'
import { useEmails, useRegenerateEmail, useDeleteEmail, useUpdateEmailStatus } from '@/hooks/useEmails'
import { useAuthStore } from '@/stores/authStore'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Select } from '@/components/ui/Select'
import { Badge } from '@/components/ui/Badge'
import type { Email } from '@/types/email.types'

export const EmailsList = () => {
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  const clientId = useAuthStore((state) => state.clientId)

  // State
  const [searchQuery, setSearchQuery] = useState(searchParams.get('search') || '')
  const [statusFilter, setStatusFilter] = useState(searchParams.get('status') || 'all')
  const [hasReplyFilter, setHasReplyFilter] = useState(searchParams.get('has_reply') || 'all')
  const [page, setPage] = useState(Number(searchParams.get('page')) || 0)
  const [pageSize, setPageSize] = useState(Number(searchParams.get('limit')) || 50)
  const [sorting, setSorting] = useState<SortingState>([])
  const [selectedRows, setSelectedRows] = useState<Set<number>>(new Set())

  // Preview drawer state
  const [previewEmail, setPreviewEmail] = useState<Email | null>(null)
  const [isPreviewOpen, setIsPreviewOpen] = useState(false)

  // Build filters
  const filters = useMemo(() => {
    const f: any = {}
    if (statusFilter !== 'all') f.status = statusFilter
    if (hasReplyFilter !== 'all') f.has_reply = hasReplyFilter === 'yes'
    return f
  }, [statusFilter, hasReplyFilter])

  // Fetch emails
  const { data: emails = [], isLoading, error, refetch } = useEmails(
    clientId,
    filters,
    { skip: page * pageSize, limit: pageSize }
  )

  // Mutations
  const regenerateMutation = useRegenerateEmail()
  const deleteMutation = useDeleteEmail()
  const updateStatusMutation = useUpdateEmailStatus()

  // Filter by search query (client-side)
  const filteredEmails = useMemo(() => {
    if (!searchQuery) return emails
    const query = searchQuery.toLowerCase()
    return emails.filter(
      (email) =>
        email.subject?.toLowerCase().includes(query) ||
        email.body?.toLowerCase().includes(query) ||
        email.leads?.name?.toLowerCase().includes(query) ||
        email.leads?.company_name?.toLowerCase().includes(query)
    )
  }, [emails, searchQuery])

  // Status badge variant mapping
  const getStatusVariant = (status: string) => {
    const map: Record<string, 'default' | 'success' | 'warning' | 'error' | 'secondary'> = {
      pending: 'secondary',
      sent: 'default',
      replied: 'success',
      failed: 'error',
      bounced: 'warning',
    }
    return map[status] || 'secondary'
  }

  // Table columns
  const columns = useMemo<ColumnDef<Email>[]>(
    () => [
      {
        id: 'select',
        header: ({ table }) => (
          <input
            type="checkbox"
            checked={table.getIsAllRowsSelected()}
            onChange={table.getToggleAllRowsSelectedHandler()}
            className="w-4 h-4"
          />
        ),
        cell: ({ row }) => (
          <input
            type="checkbox"
            checked={selectedRows.has(row.original.id)}
            onChange={(e) => {
              const newSelected = new Set(selectedRows)
              if (e.target.checked) {
                newSelected.add(row.original.id)
              } else {
                newSelected.delete(row.original.id)
              }
              setSelectedRows(newSelected)
            }}
            className="w-4 h-4"
          />
        ),
      },
      {
        accessorKey: 'leads.name',
        header: 'Lead Name',
        cell: ({ row }) => row.original.leads?.name || '—',
      },
      {
        accessorKey: 'leads.company_name',
        header: 'Company',
        cell: ({ row }) => (
          <span className="font-medium">{row.original.leads?.company_name || '—'}</span>
        ),
      },
      {
        accessorKey: 'subject',
        header: 'Subject',
        cell: ({ getValue }) => (
          <span className="max-w-xs truncate block">{getValue() as string}</span>
        ),
      },
      {
        accessorKey: 'email_status',
        header: 'Status',
        cell: ({ getValue }) => {
          const status = getValue() as string
          return <Badge variant={getStatusVariant(status)}>{status}</Badge>
        },
      },
      {
        accessorKey: 'email_sent_at',
        header: 'Sent Date',
        cell: ({ getValue }) => {
          const date = getValue() as string | null
          return date ? format(new Date(date), 'MMM d, yyyy HH:mm') : '—'
        },
      },
      {
        accessorKey: 'reply_received',
        header: 'Reply',
        cell: ({ getValue, row }) => {
          const replied = getValue() as boolean
          return replied ? (
            <span className="flex items-center gap-1 text-green-600">
              <CheckCircle className="w-4 h-4" />
              <span className="text-sm">
                {row.original.reply_received_at &&
                  format(new Date(row.original.reply_received_at), 'MMM d')}
              </span>
            </span>
          ) : (
            <span className="text-muted-foreground text-sm">—</span>
          )
        },
      },
      {
        id: 'actions',
        header: 'Actions',
        cell: ({ row }) => (
          <div className="flex items-center gap-2">
            <Button
              size="sm"
              variant="ghost"
              onClick={(e) => {
                e.stopPropagation()
                setPreviewEmail(row.original)
                setIsPreviewOpen(true)
              }}
              title="Preview"
            >
              <Eye className="w-4 h-4" />
            </Button>
            {row.original.email_status === 'pending' && (
              <Button
                size="sm"
                variant="ghost"
                onClick={(e) => {
                  e.stopPropagation()
                  handleSendEmail(row.original.id)
                }}
                title="Send"
              >
                <Send className="w-4 h-4" />
              </Button>
            )}
            <Button
              size="sm"
              variant="ghost"
              onClick={(e) => {
                e.stopPropagation()
                handleRegenerateEmail(row.original.id)
              }}
              title="Regenerate"
            >
              <RefreshCw className="w-4 h-4" />
            </Button>
            <Button
              size="sm"
              variant="ghost"
              onClick={(e) => {
                e.stopPropagation()
                handleDeleteEmail(row.original.id)
              }}
              title="Delete"
            >
              <Trash2 className="w-4 h-4 text-destructive" />
            </Button>
          </div>
        ),
      },
    ],
    [selectedRows]
  )

  // Initialize table
  const table = useReactTable({
    data: filteredEmails,
    columns,
    state: { sorting },
    onSortingChange: setSorting,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
  })

  // Handlers
  const handleSendEmail = (emailId: number) => {
    if (window.confirm('Send this email?')) {
      // TODO: Implement send email API
      console.log('Send email:', emailId)
    }
  }

  const handleRegenerateEmail = (emailId: number) => {
    regenerateMutation.mutate(
      { emailId, clientId },
      { onSuccess: () => refetch() }
    )
  }

  const handleDeleteEmail = (emailId: number) => {
    if (window.confirm('Are you sure you want to delete this email?')) {
      deleteMutation.mutate(
        { emailId, clientId },
        { onSuccess: () => refetch() }
      )
    }
  }

  const handleBulkSend = () => {
    if (selectedRows.size === 0) return
    if (window.confirm(`Send ${selectedRows.size} selected emails?`)) {
      // TODO: Implement bulk send API
      console.log('Bulk send:', Array.from(selectedRows))
    }
  }

  const handleBulkDelete = () => {
    if (selectedRows.size === 0) return
    if (window.confirm(`Delete ${selectedRows.size} selected emails?`)) {
      // TODO: Implement bulk delete
      Array.from(selectedRows).forEach((emailId) => {
        deleteMutation.mutate({ emailId, clientId })
      })
      setSelectedRows(new Set())
      refetch()
    }
  }

  const handleClearFilters = () => {
    setSearchQuery('')
    setStatusFilter('all')
    setHasReplyFilter('all')
    setPage(0)
    setSearchParams({})
  }

  return (
    <div className="p-8">
      {/* Header */}
      <div className="mb-6">
        <h1 className="text-3xl font-bold">Emails</h1>
        <p className="text-muted-foreground mt-1">
          Manage generated emails and track responses
        </p>
      </div>

      {/* Filters Card */}
      <Card className="mb-6">
        <CardContent className="pt-6">
          <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
            {/* Search */}
            <div className="md:col-span-2">
              <Input
                placeholder="Search by subject, lead, or company..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
            </div>

            {/* Status Filter */}
            <Select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              options={[
                { value: 'all', label: 'All Status' },
                { value: 'pending', label: 'Pending' },
                { value: 'sent', label: 'Sent' },
                { value: 'replied', label: 'Replied' },
                { value: 'failed', label: 'Failed' },
                { value: 'bounced', label: 'Bounced' },
              ]}
            />

            {/* Has Reply Filter */}
            <Select
              value={hasReplyFilter}
              onChange={(e) => setHasReplyFilter(e.target.value)}
              options={[
                { value: 'all', label: 'All Replies' },
                { value: 'yes', label: 'Has Reply' },
                { value: 'no', label: 'No Reply' },
              ]}
            />

            {/* Actions */}
            <div className="flex gap-2">
              <Button variant="outline" onClick={handleClearFilters} className="flex-1">
                Clear
              </Button>
              <Button variant="outline" onClick={() => refetch()}>
                <RefreshCw className="w-4 h-4" />
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Bulk Actions */}
      {selectedRows.size > 0 && (
        <Card className="mb-4 bg-primary/10 border-primary">
          <CardContent className="py-4">
            <div className="flex items-center justify-between">
              <span className="text-sm font-medium">
                {selectedRows.size} email(s) selected
              </span>
              <div className="flex gap-2">
                <Button size="sm" onClick={handleBulkSend}>
                  <Send className="w-4 h-4 mr-2" />
                  Send Selected
                </Button>
                <Button size="sm" variant="destructive" onClick={handleBulkDelete}>
                  <Trash2 className="w-4 h-4 mr-2" />
                  Delete Selected
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Data Table */}
      <Card>
        <CardHeader>
          <CardTitle>
            {filteredEmails.length} Email{filteredEmails.length !== 1 ? 's' : ''}
          </CardTitle>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="text-center py-12">
              <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
              <p className="mt-4 text-muted-foreground">Loading emails...</p>
            </div>
          ) : error ? (
            <div className="text-center py-12">
              <p className="text-destructive">Failed to load emails</p>
              <Button variant="outline" onClick={() => refetch()} className="mt-4">
                Retry
              </Button>
            </div>
          ) : filteredEmails.length === 0 ? (
            <div className="text-center py-12">
              <Mail className="w-12 h-12 mx-auto mb-4 text-muted-foreground" />
              <p className="text-muted-foreground">No emails found</p>
            </div>
          ) : (
            <>
              {/* Table */}
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead className="bg-muted/50">
                    {table.getHeaderGroups().map((headerGroup) => (
                      <tr key={headerGroup.id}>
                        {headerGroup.headers.map((header) => (
                          <th
                            key={header.id}
                            className="px-4 py-3 text-left text-sm font-medium text-foreground"
                          >
                            {flexRender(header.column.columnDef.header, header.getContext())}
                          </th>
                        ))}
                      </tr>
                    ))}
                  </thead>
                  <tbody>
                    {table.getRowModel().rows.map((row) => (
                      <tr
                        key={row.id}
                        className="border-b border-border hover:bg-muted/50 transition cursor-pointer"
                        onClick={() => {
                          setPreviewEmail(row.original)
                          setIsPreviewOpen(true)
                        }}
                      >
                        {row.getVisibleCells().map((cell) => (
                          <td key={cell.id} className="px-4 py-3 text-sm">
                            {flexRender(cell.column.columnDef.cell, cell.getContext())}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {/* Pagination */}
              <div className="mt-6 flex items-center justify-between">
                <div className="flex items-center gap-4">
                  <span className="text-sm text-muted-foreground">Page {page + 1}</span>
                  <Select
                    value={pageSize}
                    onChange={(e) => {
                      setPageSize(Number(e.target.value))
                      setPage(0)
                    }}
                    options={[
                      { value: 20, label: '20 per page' },
                      { value: 50, label: '50 per page' },
                      { value: 100, label: '100 per page' },
                    ]}
                  />
                </div>

                <div className="flex gap-2">
                  <Button
                    variant="outline"
                    onClick={() => setPage(page - 1)}
                    disabled={page === 0}
                  >
                    Previous
                  </Button>
                  <Button
                    variant="outline"
                    onClick={() => setPage(page + 1)}
                    disabled={filteredEmails.length < pageSize}
                  >
                    Next
                  </Button>
                </div>
              </div>
            </>
          )}
        </CardContent>
      </Card>

      {/* Preview Drawer */}
      {isPreviewOpen && previewEmail && (
        <div
          className="fixed inset-0 bg-black/50 z-40"
          onClick={() => setIsPreviewOpen(false)}
        >
          <div
            className="fixed right-0 top-0 h-full w-full max-w-2xl bg-background shadow-xl overflow-y-auto opacity-100"
            onClick={(e) => e.stopPropagation()}
          >
            {/* Drawer Header */}
            <div className="sticky top-0 bg-background border-b border-border p-6 flex items-center justify-between z-10">
              <h2 className="text-xl font-bold">Email Preview</h2>
              <Button variant="ghost" size="sm" onClick={() => setIsPreviewOpen(false)}>
                <X className="w-5 h-5" />
              </Button>
            </div>

            {/* Drawer Content */}
            <div className="p-6 space-y-6">
              {/* Lead Info */}
              <Card>
                <CardHeader>
                  <CardTitle className="text-base">Lead Information</CardTitle>
                </CardHeader>
                <CardContent className="space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-muted-foreground">Name</span>
                    <span className="font-medium">{previewEmail.leads?.name || '—'}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-muted-foreground">Company</span>
                    <span className="font-medium">{previewEmail.leads?.company_name}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-muted-foreground">Email</span>
                    <span className="font-medium">{previewEmail.leads?.email || '—'}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-muted-foreground">Status</span>
                    <Badge variant={getStatusVariant(previewEmail.email_status)}>
                      {previewEmail.email_status}
                    </Badge>
                  </div>
                </CardContent>
              </Card>

              {/* Email Content */}
              <Card>
                <CardHeader>
                  <CardTitle className="text-base">Email Content</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div>
                    <p className="text-sm text-muted-foreground mb-1">Subject</p>
                    <p className="font-medium">{previewEmail.subject}</p>
                  </div>
                  <div>
                    <p className="text-sm text-muted-foreground mb-2">Body</p>
                    <div className="p-4 bg-muted rounded-lg whitespace-pre-wrap text-sm">
                      {previewEmail.body}
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Research Hook */}
              {previewEmail.research_hook && (
                <Card>
                  <CardHeader>
                    <CardTitle className="text-base">Research Hook</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <p className="text-sm whitespace-pre-wrap">{previewEmail.research_hook}</p>
                  </CardContent>
                </Card>
              )}

              {/* Metadata */}
              <Card>
                <CardHeader>
                  <CardTitle className="text-base">Metadata</CardTitle>
                </CardHeader>
                <CardContent className="space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-muted-foreground">Created</span>
                    <span className="text-sm">
                      {format(new Date(previewEmail.created_at), 'MMM d, yyyy HH:mm')}
                    </span>
                  </div>
                  {previewEmail.email_sent_at && (
                    <div className="flex items-center justify-between">
                      <span className="text-sm text-muted-foreground">Sent</span>
                      <span className="text-sm">
                        {format(new Date(previewEmail.email_sent_at), 'MMM d, yyyy HH:mm')}
                      </span>
                    </div>
                  )}
                  {previewEmail.reply_received && previewEmail.reply_received_at && (
                    <div className="flex items-center justify-between">
                      <span className="text-sm text-muted-foreground">Reply Received</span>
                      <span className="text-sm text-green-600">
                        {format(new Date(previewEmail.reply_received_at), 'MMM d, yyyy HH:mm')}
                      </span>
                    </div>
                  )}
                </CardContent>
              </Card>

              {/* Actions */}
              <div className="flex gap-2">
                <Button
                  className="flex-1"
                  onClick={() => navigate(`/emails/${previewEmail.id}`)}
                >
                  <ExternalLink className="w-4 h-4 mr-2" />
                  View Full Details
                </Button>
                {previewEmail.email_status === 'pending' && (
                  <Button onClick={() => handleSendEmail(previewEmail.id)}>
                    <Send className="w-4 h-4 mr-2" />
                    Send
                  </Button>
                )}
                <Button
                  variant="outline"
                  onClick={() => {
                    handleRegenerateEmail(previewEmail.id)
                    setIsPreviewOpen(false)
                  }}
                >
                  <RefreshCw className="w-4 h-4" />
                </Button>
                <Button
                  variant="outline"
                  onClick={() => {
                    handleDeleteEmail(previewEmail.id)
                    setIsPreviewOpen(false)
                  }}
                >
                  <Trash2 className="w-4 h-4" />
                </Button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
