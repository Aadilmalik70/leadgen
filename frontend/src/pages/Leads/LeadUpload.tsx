import React, { useState, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { useDropzone } from 'react-dropzone'
import { Upload, FileText, CheckCircle, AlertCircle, ArrowLeft, X } from 'lucide-react'
import { useUploadLeads } from '@/hooks/useLeads'
import { useAuthStore } from '@/stores/authStore'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Select } from '@/components/ui/Select'
import type { LeadImportResult } from '@/types/lead.types'

type UploadStep = 'upload' | 'mapping' | 'settings' | 'progress' | 'complete'

interface ColumnMapping {
  csvColumn: string
  systemField: string
}

export const LeadUpload = () => {
  const navigate = useNavigate()
  const clientId = useAuthStore((state) => state.clientId)
  const uploadMutation = useUploadLeads()

  // State
  const [step, setStep] = useState<UploadStep>('upload')
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [csvHeaders, setCsvHeaders] = useState<string[]>([])
  const [csvPreview, setCsvPreview] = useState<string[][]>([])
  const [columnMappings, setColumnMappings] = useState<ColumnMapping[]>([])
  const [autoProcess, setAutoProcess] = useState(false)
  const [uploadResult, setUploadResult] = useState<LeadImportResult | null>(null)

  // System fields that can be mapped
  const systemFields = [
    { value: '', label: '-- Skip Column --' },
    { value: 'company_name', label: 'Company Name (required)' },
    { value: 'company_website', label: 'Website (required)' },
    { value: 'name', label: 'Contact Name' },
    { value: 'email', label: 'Email' },
    { value: 'role', label: 'Role/Title' },
    { value: 'industry', label: 'Industry' },
    { value: 'employee_count', label: 'Employee Count' },
    { value: 'revenue', label: 'Revenue' },
    { value: 'linkedin', label: 'LinkedIn URL' },
    { value: 'seniority', label: 'Seniority' },
    { value: 'technologies', label: 'Technologies' },
  ]

  // Parse CSV file
  const parseCSV = (file: File) => {
    const reader = new FileReader()
    reader.onload = (e) => {
      const text = e.target?.result as string
      const lines = text.split('\n').filter((line) => line.trim())

      if (lines.length === 0) {
        alert('CSV file is empty')
        return
      }

      // Parse headers
      const headers = lines[0].split(',').map((h) => h.trim().replace(/^"|"$/g, ''))
      setCsvHeaders(headers)

      // Parse preview rows (first 5)
      const preview = lines.slice(1, 6).map((line) => {
        return line.split(',').map((cell) => cell.trim().replace(/^"|"$/g, ''))
      })
      setCsvPreview(preview)

      // Auto-detect column mappings
      const mappings = autoDetectMappings(headers)
      setColumnMappings(mappings)

      setStep('mapping')
    }
    reader.readAsText(file)
  }

  // Auto-detect column mappings based on header names
  const autoDetectMappings = (headers: string[]): ColumnMapping[] => {
    return headers.map((header) => {
      const lowerHeader = header.toLowerCase()

      // Mapping logic
      if (lowerHeader.includes('company') && lowerHeader.includes('name')) {
        return { csvColumn: header, systemField: 'company_name' }
      }
      if (lowerHeader.includes('website') || lowerHeader.includes('url')) {
        return { csvColumn: header, systemField: 'company_website' }
      }
      if (lowerHeader.includes('first') && lowerHeader.includes('name')) {
        return { csvColumn: header, systemField: 'name' }
      }
      if (lowerHeader === 'name' || lowerHeader === 'contact name') {
        return { csvColumn: header, systemField: 'name' }
      }
      if (lowerHeader === 'email' || lowerHeader.includes('email')) {
        return { csvColumn: header, systemField: 'email' }
      }
      if (lowerHeader.includes('title') || lowerHeader === 'role') {
        return { csvColumn: header, systemField: 'role' }
      }
      if (lowerHeader.includes('industry')) {
        return { csvColumn: header, systemField: 'industry' }
      }
      if (lowerHeader.includes('employee') || lowerHeader.includes('company size')) {
        return { csvColumn: header, systemField: 'employee_count' }
      }
      if (lowerHeader.includes('revenue')) {
        return { csvColumn: header, systemField: 'revenue' }
      }
      if (lowerHeader.includes('linkedin')) {
        return { csvColumn: header, systemField: 'linkedin' }
      }
      if (lowerHeader.includes('seniority')) {
        return { csvColumn: header, systemField: 'seniority' }
      }
      if (lowerHeader.includes('technolog')) {
        return { csvColumn: header, systemField: 'technologies' }
      }

      return { csvColumn: header, systemField: '' }
    })
  }

  // Dropzone
  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) {
      const file = acceptedFiles[0]
      if (file.type !== 'text/csv' && !file.name.endsWith('.csv')) {
        alert('Please upload a CSV file')
        return
      }
      if (file.size > 10 * 1024 * 1024) {
        alert('File size must be less than 10MB')
        return
      }
      setSelectedFile(file)
      parseCSV(file)
    }
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'text/csv': ['.csv'] },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024,
  })

  // Handle column mapping change
  const handleMappingChange = (csvColumn: string, systemField: string) => {
    setColumnMappings((prev) =>
      prev.map((m) => (m.csvColumn === csvColumn ? { ...m, systemField } : m))
    )
  }

  // Validate mappings
  const validateMappings = (): boolean => {
    const hasCompanyName = columnMappings.some((m) => m.systemField === 'company_name')
    const hasWebsite = columnMappings.some((m) => m.systemField === 'company_website')

    if (!hasCompanyName) {
      alert('Company Name is required. Please map a column to Company Name.')
      return false
    }
    if (!hasWebsite) {
      alert('Website is required. Please map a column to Website.')
      return false
    }
    return true
  }

  // Handle upload
  const handleUpload = () => {
    if (!selectedFile) return

    setStep('progress')

    uploadMutation.mutate(
      { file: selectedFile, clientId },
      {
        onSuccess: (data) => {
          setUploadResult(data)
          setStep('complete')
        },
        onError: (error: any) => {
          alert(error.response?.data?.detail || 'Upload failed')
          setStep('settings')
        },
      }
    )
  }

  // Reset form
  const handleReset = () => {
    setStep('upload')
    setSelectedFile(null)
    setCsvHeaders([])
    setCsvPreview([])
    setColumnMappings([])
    setAutoProcess(false)
    setUploadResult(null)
  }

  return (
    <div className="p-8 max-w-6xl mx-auto">
      {/* Header */}
      <div className="mb-6">
        <Button variant="ghost" onClick={() => navigate('/leads')} className="mb-4">
          <ArrowLeft className="w-4 h-4 mr-2" />
          Back to Leads
        </Button>
        <h1 className="text-3xl font-bold">Upload Leads</h1>
        <p className="text-muted-foreground mt-1">
          Import leads from CSV file
        </p>
      </div>

      {/* Progress Steps */}
      <div className="mb-8">
        <div className="flex items-center justify-between max-w-2xl">
          {[
            { key: 'upload', label: 'Upload' },
            { key: 'mapping', label: 'Column Mapping' },
            { key: 'settings', label: 'Settings' },
            { key: 'complete', label: 'Complete' },
          ].map((s, index) => (
            <div key={s.key} className="flex items-center">
              <div
                className={`flex items-center justify-center w-8 h-8 rounded-full ${
                  step === s.key
                    ? 'bg-primary text-primary-foreground'
                    : ['upload', 'mapping', 'settings'].indexOf(step) >
                      ['upload', 'mapping', 'settings'].indexOf(s.key)
                    ? 'bg-green-500 text-white'
                    : 'bg-muted text-muted-foreground'
                }`}
              >
                {['upload', 'mapping', 'settings'].indexOf(step) >
                ['upload', 'mapping', 'settings'].indexOf(s.key) ? (
                  <CheckCircle className="w-4 h-4" />
                ) : (
                  index + 1
                )}
              </div>
              <span className="ml-2 text-sm font-medium">{s.label}</span>
              {index < 3 && <div className="w-16 h-0.5 bg-muted mx-4" />}
            </div>
          ))}
        </div>
      </div>

      {/* Step 1: Upload */}
      {step === 'upload' && (
        <Card>
          <CardHeader>
            <CardTitle>Select CSV File</CardTitle>
            <CardDescription>
              Upload a CSV file containing your leads. Maximum file size: 10MB
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div
              {...getRootProps()}
              className={`
                border-2 border-dashed rounded-lg p-12 text-center cursor-pointer
                transition-colors
                ${
                  isDragActive
                    ? 'border-primary bg-primary/5'
                    : 'border-border hover:border-primary hover:bg-muted/50'
                }
              `}
            >
              <input {...getInputProps()} />
              <Upload className="w-12 h-12 mx-auto mb-4 text-muted-foreground" />
              {isDragActive ? (
                <p className="text-lg font-medium">Drop the file here</p>
              ) : (
                <>
                  <p className="text-lg font-medium mb-2">
                    Drag & drop a CSV file here
                  </p>
                  <p className="text-sm text-muted-foreground mb-4">or</p>
                  <Button variant="outline">Browse Files</Button>
                </>
              )}
            </div>

            {selectedFile && (
              <div className="mt-4 p-4 bg-muted rounded-lg flex items-center justify-between">
                <div className="flex items-center">
                  <FileText className="w-5 h-5 mr-3 text-primary" />
                  <div>
                    <p className="font-medium">{selectedFile.name}</p>
                    <p className="text-sm text-muted-foreground">
                      {(selectedFile.size / 1024).toFixed(2)} KB
                    </p>
                  </div>
                </div>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => setSelectedFile(null)}
                >
                  <X className="w-4 h-4" />
                </Button>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {/* Step 2: Column Mapping */}
      {step === 'mapping' && (
        <Card>
          <CardHeader>
            <CardTitle>Map CSV Columns</CardTitle>
            <CardDescription>
              Match your CSV columns to system fields. Required fields are marked.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {columnMappings.map((mapping, index) => (
                <div key={mapping.csvColumn} className="grid grid-cols-2 gap-4 items-center">
                  <div>
                    <p className="font-medium mb-1">{mapping.csvColumn}</p>
                    {csvPreview.length > 0 && (
                      <p className="text-sm text-muted-foreground truncate">
                        Example: {csvPreview[0][index] || '—'}
                      </p>
                    )}
                  </div>
                  <Select
                    value={mapping.systemField}
                    onChange={(e) => handleMappingChange(mapping.csvColumn, e.target.value)}
                    options={systemFields}
                  />
                </div>
              ))}
            </div>

            {csvPreview.length > 0 && (
              <div className="mt-6">
                <h3 className="font-medium mb-3">Preview (First 5 Rows)</h3>
                <div className="overflow-x-auto">
                  <table className="w-full border border-border rounded-lg">
                    <thead className="bg-muted">
                      <tr>
                        {csvHeaders.map((header) => (
                          <th key={header} className="px-4 py-2 text-left text-sm font-medium">
                            {header}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {csvPreview.map((row, rowIndex) => (
                        <tr key={rowIndex} className="border-t border-border">
                          {row.map((cell, cellIndex) => (
                            <td key={cellIndex} className="px-4 py-2 text-sm">
                              {cell || '—'}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            <div className="mt-6 flex gap-4">
              <Button variant="outline" onClick={() => setStep('upload')}>
                Back
              </Button>
              <Button
                onClick={() => {
                  if (validateMappings()) {
                    setStep('settings')
                  }
                }}
              >
                Continue
              </Button>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Step 3: Settings */}
      {step === 'settings' && (
        <Card>
          <CardHeader>
            <CardTitle>Import Settings</CardTitle>
            <CardDescription>
              Configure how leads should be imported
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-6">
              <div>
                <label className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    checked={autoProcess}
                    onChange={(e) => setAutoProcess(e.target.checked)}
                    className="w-4 h-4"
                  />
                  <span className="font-medium">Auto-process leads after import</span>
                </label>
                <p className="text-sm text-muted-foreground mt-1 ml-6">
                  Automatically generate emails for imported leads
                </p>
              </div>

              <div className="p-4 bg-muted rounded-lg">
                <h4 className="font-medium mb-2">Import Summary</h4>
                <ul className="text-sm space-y-1">
                  <li>
                    <strong>File:</strong> {selectedFile?.name}
                  </li>
                  <li>
                    <strong>Columns Mapped:</strong>{' '}
                    {columnMappings.filter((m) => m.systemField).length} /{' '}
                    {columnMappings.length}
                  </li>
                  <li>
                    <strong>Required Fields:</strong>{' '}
                    {columnMappings.some((m) => m.systemField === 'company_name') &&
                    columnMappings.some((m) => m.systemField === 'company_website')
                      ? '✅ All mapped'
                      : '❌ Missing required fields'}
                  </li>
                </ul>
              </div>
            </div>

            <div className="mt-6 flex gap-4">
              <Button variant="outline" onClick={() => setStep('mapping')}>
                Back
              </Button>
              <Button onClick={handleUpload} disabled={uploadMutation.isPending}>
                {uploadMutation.isPending ? 'Uploading...' : 'Upload Leads'}
              </Button>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Step 4: Progress */}
      {step === 'progress' && (
        <Card>
          <CardContent className="py-12">
            <div className="text-center">
              <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-primary mb-4"></div>
              <h3 className="text-xl font-medium mb-2">Uploading Leads...</h3>
              <p className="text-muted-foreground">
                Please wait while we process your file
              </p>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Step 5: Complete */}
      {step === 'complete' && uploadResult && (
        <Card>
          <CardContent className="py-12">
            <div className="text-center max-w-md mx-auto">
              <CheckCircle className="w-16 h-16 mx-auto mb-4 text-green-500" />
              <h3 className="text-2xl font-bold mb-2">Upload Complete!</h3>
              <p className="text-muted-foreground mb-6">{uploadResult.message}</p>

              <div className="grid grid-cols-3 gap-4 mb-8">
                <div className="p-4 bg-muted rounded-lg">
                  <p className="text-2xl font-bold text-primary">{uploadResult.total_leads}</p>
                  <p className="text-sm text-muted-foreground">Total Leads</p>
                </div>
                <div className="p-4 bg-muted rounded-lg">
                  <p className="text-2xl font-bold text-green-500">{uploadResult.new_leads}</p>
                  <p className="text-sm text-muted-foreground">New Leads</p>
                </div>
                <div className="p-4 bg-muted rounded-lg">
                  <p className="text-2xl font-bold text-yellow-500">
                    {uploadResult.duplicates_skipped}
                  </p>
                  <p className="text-sm text-muted-foreground">Duplicates</p>
                </div>
              </div>

              <div className="flex gap-4 justify-center">
                <Button onClick={() => navigate('/leads')}>View Leads</Button>
                <Button variant="outline" onClick={handleReset}>
                  Upload Another File
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
