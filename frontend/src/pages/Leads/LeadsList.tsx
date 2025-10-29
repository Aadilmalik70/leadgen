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
import { Search, Trash2, Eye, Mail, RefreshCw, Upload } from 'lucide-react'
import { useLeads, useDeleteLead, useProcessLeads } from '@/hooks/useLeads'
import { useAuthStore } from '@/stores/authStore'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Select } from '@/components/ui/Select'
import { Badge } from '@/components/ui/Badge'
import type { Lead } from '@/types/lead.types'

export const LeadsList = () => {
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  const clientId = useAuthStore((state) => state.clientId)

  // State from URL params
  const [searchQuery, setSearchQuery] = useState(searchParams.get('search') || '')
  const [statusFilter, setStatusFilter] = useState(searchParams.get('status') || 'all')
  const [page, setPage] = useState(Number(searchParams.get('page')) || 0)
  const [pageSize, setPageSize] = useState(Number(searchParams.get('limit')) || 50)

  // Table sorting
  const [sorting, setSorting] = useState<SortingState>([])

  // Selected rows for bulk actions
  const [selectedRows, setSelectedRows] = useState<Set<number>>(new Set())

  // Build filters object
  const filters = useMemo(() => {
    const f: any = {}
    if (statusFilter !== 'all') f.status = statusFilter
    return f
  }, [statusFilter])

  // Fetch leads
  const { data: leads = [], isLoading, error, refetch } = useLeads(
    clientId,
    filters,
    { skip: page * pageSize, limit: pageSize }
  )

  // Mutations
  const deleteMutation = useDeleteLead()
  const processMutation = useProcessLeads()

  // Filter leads by search query (client-side for now)
  const filteredLeads = useMemo(() => {
    if (!searchQuery) return leads
    const query = searchQuery.toLowerCase()
    return leads.filter(
      (lead) =>
        lead.name?.toLowerCase().includes(query) ||
        lead.company_name?.toLowerCase().includes(query) ||
        lead.email?.toLowerCase().includes(query) ||
        lead.role?.toLowerCase().includes(query)
    )
  }, [leads, searchQuery])

  // Table columns
  const columns = useMemo<ColumnDef<Lead>[]>(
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
        accessorKey: 'name',
        header: 'Name',
        cell: ({ getValue }) => getValue() || '—',
      },
      {
        accessorKey: 'company_name',
        header: 'Company',
        cell: ({ getValue }) => (
          <span className="font-medium">{getValue() as string}</span>
        ),
      },
      {
        accessorKey: 'role',
        header: 'Role',
        cell: ({ getValue }) => getValue() || '—',
      },
      {
        accessorKey: 'email',
        header: 'Email',
        cell: ({ getValue }) => {
          const email = getValue() as string | null
          return email ? (
            <a href={`mailto:${email}`} className="text-primary hover:underline">
              {email}
            </a>
          ) : (
            '—'
          )
        },
      },
      {
        accessorKey: 'status',
        header: 'Status',
        cell: ({ getValue }) => {
          const status = getValue() as string
          const variantMap: Record<string, 'default' | 'success' | 'warning' | 'error'> = {
            new: 'default',
            processed: 'success',
            error: 'error',
          }
          return <Badge variant={variantMap[status] || 'default'}>{status}</Badge>
        },
      },
      {
        accessorKey: 'created_at',
        header: 'Created',
        cell: ({ getValue }) => {
          const date = getValue() as string
          return format(new Date(date), 'MMM d, yyyy')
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
              onClick={() => handleViewLead(row.original.id)}
              title="View Details"
            >
              <Eye className="w-4 h-4" />
            </Button>
            {row.original.status === 'new' && (
              <Button
                size="sm"
                variant="ghost"
                onClick={() => handleProcessLead(row.original.id)}
                title="Process Lead"
              >
                <Mail className="w-4 h-4" />
              </Button>
            )}
            <Button
              size="sm"
              variant="ghost"
              onClick={() => handleDeleteLead(row.original.id)}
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
    data: filteredLeads,
    columns,
    state: { sorting },
    onSortingChange: setSorting,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
  })

  // Handlers
  const handleViewLead = (leadId: number) => {
    navigate(`/leads/${leadId}`)
  }

  const handleProcessLead = (leadId: number) => {
    processMutation.mutate(
      { client_id: clientId, lead_ids: [leadId] },
      {
        onSuccess: () => {
          refetch()
        },
      }
    )
  }

  const handleDeleteLead = (leadId: number) => {
    if (window.confirm('Are you sure you want to delete this lead?')) {
      deleteMutation.mutate(
        { leadId, clientId },
        {
          onSuccess: () => {
            refetch()
          },
        }
      )
    }
  }

  const handleBulkDelete = () => {
    if (selectedRows.size === 0) return
    if (window.confirm(`Delete ${selectedRows.size} selected leads?`)) {
      // TODO: Implement bulk delete API
      console.log('Bulk delete:', Array.from(selectedRows))
    }
  }

  const handleBulkProcess = () => {
    if (selectedRows.size === 0) return
    processMutation.mutate(
      { client_id: clientId, lead_ids: Array.from(selectedRows) },
      {
        onSuccess: () => {
          setSelectedRows(new Set())
          refetch()
        },
      }
    )
  }

  const handleClearFilters = () => {
    setSearchQuery('')
    setStatusFilter('all')
    setPage(0)
    setSearchParams({})
  }

  const handlePageChange = (newPage: number) => {
    setPage(newPage)
    setSearchParams({ page: newPage.toString(), limit: pageSize.toString() })
  }

  const handlePageSizeChange = (newPageSize: number) => {
    setPageSize(newPageSize)
    setPage(0)
    setSearchParams({ page: '0', limit: newPageSize.toString() })
  }

  return (
    <div className="p-8">
      {/* Header */}
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Leads</h1>
          <p className="text-muted-foreground mt-1">
            Manage and process your lead database
          </p>
        </div>
        <Button onClick={() => navigate('/leads/upload')}>
          <Upload className="w-4 h-4 mr-2" />
          Upload CSV
        </Button>
      </div>

      {/* Filters Card */}
      <Card className="mb-6">
        <CardContent className="pt-6">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            {/* Search */}
            <div className="md:col-span-2">
              <Input
                placeholder="Search by name, company, email..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full"
              />
            </div>

            {/* Status Filter */}
            <Select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              options={[
                { value: 'all', label: 'All Status' },
                { value: 'new', label: 'New' },
                { value: 'processed', label: 'Processed' },
                { value: 'error', label: 'Error' },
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
                {selectedRows.size} lead(s) selected
              </span>
              <div className="flex gap-2">
                <Button size="sm" onClick={handleBulkProcess}>
                  <Mail className="w-4 h-4 mr-2" />
                  Process Selected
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
            {filteredLeads.length} Lead{filteredLeads.length !== 1 ? 's' : ''}
          </CardTitle>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="text-center py-12">
              <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
              <p className="mt-4 text-muted-foreground">Loading leads...</p>
            </div>
          ) : error ? (
            <div className="text-center py-12">
              <p className="text-destructive">Failed to load leads</p>
              <Button variant="outline" onClick={() => refetch()} className="mt-4">
                Retry
              </Button>
            </div>
          ) : filteredLeads.length === 0 ? (
            <div className="text-center py-12">
              <p className="text-muted-foreground">No leads found</p>
              <p className="text-sm text-muted-foreground mt-2">
                Upload a CSV file to get started
              </p>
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
                            {header.isPlaceholder
                              ? null
                              : flexRender(
                                  header.column.columnDef.header,
                                  header.getContext()
                                )}
                          </th>
                        ))}
                      </tr>
                    ))}
                  </thead>
                  <tbody>
                    {table.getRowModel().rows.map((row) => (
                      <tr
                        key={row.id}
                        className="border-b border-border hover:bg-muted/50 transition"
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
                  <span className="text-sm text-muted-foreground">
                    Page {page + 1}
                  </span>
                  <Select
                    value={pageSize}
                    onChange={(e) => handlePageSizeChange(Number(e.target.value))}
                    options={[
                      { value: 20, label: '20 per page' },
                      { value: 50, label: '50 per page' },
                      { value: 100, label: '100 per page' },
                      { value: 500, label: '500 per page' },
                    ]}
                  />
                </div>

                <div className="flex gap-2">
                  <Button
                    variant="outline"
                    onClick={() => handlePageChange(page - 1)}
                    disabled={page === 0}
                  >
                    Previous
                  </Button>
                  <Button
                    variant="outline"
                    onClick={() => handlePageChange(page + 1)}
                    disabled={filteredLeads.length < pageSize}
                  >
                    Next
                  </Button>
                </div>
              </div>
            </>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
