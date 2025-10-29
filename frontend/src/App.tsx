import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { QueryClientProvider } from '@tanstack/react-query'
import { ReactQueryDevtools } from '@tanstack/react-query-devtools'
import { Toaster } from 'react-hot-toast'
import { queryClient } from '@/lib/queryClient'
import { Dashboard } from '@/pages/Dashboard'
import { LeadsList } from '@/pages/Leads/LeadsList'
import { LeadUpload } from '@/pages/Leads/LeadUpload'
import { LeadDetail } from '@/pages/Leads/LeadDetail'
import { EmailsList } from '@/pages/Emails/EmailsList'
import { EmailDetail } from '@/pages/Emails/EmailDetail'

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <div className="min-h-screen bg-background">
          <Routes>
            <Route path="/" element={<Navigate to="/dashboard" replace />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/leads" element={<LeadsList />} />
            <Route path="/leads/upload" element={<LeadUpload />} />
            <Route path="/leads/:id" element={<LeadDetail />} />
            <Route path="/emails" element={<EmailsList />} />
            <Route path="/emails/:id" element={<EmailDetail />} />
            {/* Add more routes here as we build pages */}
          </Routes>
        </div>
      </BrowserRouter>
      <Toaster position="top-right" />
      <ReactQueryDevtools initialIsOpen={false} />
    </QueryClientProvider>
  )
}

export default App
