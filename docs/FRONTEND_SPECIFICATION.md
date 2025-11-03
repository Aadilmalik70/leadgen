# Frontend Application Specification
## B2B Lead Generation & Email Automation Platform

**Version**: 1.0
**Status**: Planning & Design Phase
**Backend API**: Lead Generation API v1.0.0
**Target Launch**: Q1 2026

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Technology Stack](#technology-stack)
3. [Architecture & Structure](#architecture--structure)
4. [User Roles & Permissions](#user-roles--permissions)
5. [Page Specifications](#page-specifications)
6. [Component Library](#component-library)
7. [User Workflows](#user-workflows)
8. [API Integration](#api-integration)
9. [UI/UX Design Guidelines](#uiux-design-guidelines)
10. [State Management](#state-management)
11. [Authentication & Security](#authentication--security)
12. [Performance Requirements](#performance-requirements)
13. [Development Roadmap](#development-roadmap)

---

## Executive Summary

### Project Overview

A modern, responsive web application for B2B lead generation and email automation. The platform enables sales teams to:
- Import and manage B2B leads from CSV files (Apollo.io format)
- Automate website research and AI-powered email personalization
- Send automated email campaigns with follow-up sequences
- Track email performance with real-time analytics
- Monitor reply rates and engagement metrics

### Key Features

**Lead Management**
- CSV upload with intelligent column mapping (Apollo.io optimized)
- Bulk import with de-duplication
- Lead enrichment data visualization
- Status tracking and filtering

**Email Automation**
- AI-powered email generation (GPT-4 integration)
- Batch sending with configurable delays
- Automated follow-up sequences
- IMAP reply detection and tracking

**Analytics & Reporting**
- Real-time email statistics dashboard
- Reply rate tracking
- Campaign performance metrics
- Lead conversion funnel visualization

**Multi-Client Management**
- Client configuration management
- Per-client email personas
- Value proposition customization
- Client-specific reporting

---

## Technology Stack

### Frontend Framework
**Primary**: **React 18+ with TypeScript**

**Rationale**:
- Strong ecosystem and community support
- TypeScript for type safety and better developer experience
- Excellent performance with React 18 concurrent features
- Rich component libraries available

**Alternative**: Next.js 14+ (if SSR/SSG needed)

### State Management
**Primary**: **Zustand** (lightweight, TypeScript-first)

**Rationale**:
- Simpler than Redux with less boilerplate
- Built-in TypeScript support
- Easy to learn and maintain
- Excellent performance

**Data Fetching**: **TanStack Query (React Query)**
- Automatic caching and background refetching
- Optimistic updates
- Request deduplication
- Built-in loading and error states

### UI Component Library
**Primary**: **shadcn/ui + Tailwind CSS**

**Rationale**:
- Copy-paste components (no npm bloat)
- Built on Radix UI primitives (accessibility-first)
- Fully customizable with Tailwind
- Modern design aesthetic

**Additional Libraries**:
- **Recharts** - Data visualization and charts
- **React Table (TanStack Table)** - Advanced data tables
- **React Hook Form** - Form management and validation
- **Zod** - Schema validation
- **date-fns** - Date manipulation
- **React Hot Toast** - Notifications

### Routing
**React Router v6**
- Nested routing
- Lazy loading for code splitting
- Protected routes
- URL state management

### Build Tools
- **Vite** - Lightning-fast dev server and builds
- **TypeScript** - Type safety
- **ESLint + Prettier** - Code quality
- **Vitest** - Unit testing
- **Playwright** - E2E testing

### Development Tools
- **VS Code** - Primary IDE
- **Storybook** - Component development
- **Mock Service Worker (MSW)** - API mocking
- **Chromatic** - Visual regression testing

---

## Architecture & Structure

### Project Structure

```
frontend/
├── public/
│   ├── favicon.ico
│   └── assets/
│       └── images/
├── src/
│   ├── app/                    # App-level setup
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── routes.tsx
│   ├── components/             # Reusable components
│   │   ├── ui/                # shadcn/ui components
│   │   │   ├── button.tsx
│   │   │   ├── card.tsx
│   │   │   ├── table.tsx
│   │   │   └── ...
│   │   ├── layout/            # Layout components
│   │   │   ├── Header.tsx
│   │   │   ├── Sidebar.tsx
│   │   │   ├── Footer.tsx
│   │   │   └── DashboardLayout.tsx
│   │   ├── leads/             # Lead-specific components
│   │   │   ├── LeadCard.tsx
│   │   │   ├── LeadTable.tsx
│   │   │   ├── LeadUploadModal.tsx
│   │   │   └── LeadFilters.tsx
│   │   ├── emails/            # Email-specific components
│   │   │   ├── EmailCard.tsx
│   │   │   ├── EmailTable.tsx
│   │   │   ├── EmailPreview.tsx
│   │   │   └── EmailComposer.tsx
│   │   ├── automation/        # Automation components
│   │   │   ├── CampaignBuilder.tsx
│   │   │   ├── AutomationFlow.tsx
│   │   │   └── ScheduleConfig.tsx
│   │   └── analytics/         # Analytics components
│   │       ├── StatCard.tsx
│   │       ├── EmailChart.tsx
│   │       └── ConversionFunnel.tsx
│   ├── pages/                 # Page components
│   │   ├── Dashboard.tsx
│   │   ├── Leads/
│   │   │   ├── LeadsList.tsx
│   │   │   ├── LeadDetail.tsx
│   │   │   └── LeadUpload.tsx
│   │   ├── Emails/
│   │   │   ├── EmailsList.tsx
│   │   │   ├── EmailDetail.tsx
│   │   │   └── EmailComposer.tsx
│   │   ├── Automation/
│   │   │   ├── CampaignsList.tsx
│   │   │   ├── CampaignBuilder.tsx
│   │   │   └── CampaignDetail.tsx
│   │   ├── Analytics/
│   │   │   └── AnalyticsDashboard.tsx
│   │   ├── Settings/
│   │   │   ├── Profile.tsx
│   │   │   ├── ClientConfig.tsx
│   │   │   └── EmailSettings.tsx
│   │   └── Auth/
│   │       ├── Login.tsx
│   │       └── Register.tsx
│   ├── hooks/                 # Custom React hooks
│   │   ├── useLeads.ts
│   │   ├── useEmails.ts
│   │   ├── useAutomation.ts
│   │   ├── useAnalytics.ts
│   │   └── useAuth.ts
│   ├── services/              # API service layer
│   │   ├── api.ts            # Axios instance
│   │   ├── leads.service.ts
│   │   ├── emails.service.ts
│   │   ├── automation.service.ts
│   │   └── auth.service.ts
│   ├── stores/                # Zustand stores
│   │   ├── authStore.ts
│   │   ├── leadsStore.ts
│   │   ├── emailsStore.ts
│   │   └── uiStore.ts
│   ├── types/                 # TypeScript types
│   │   ├── api.types.ts
│   │   ├── lead.types.ts
│   │   ├── email.types.ts
│   │   └── automation.types.ts
│   ├── utils/                 # Utility functions
│   │   ├── formatters.ts
│   │   ├── validators.ts
│   │   ├── constants.ts
│   │   └── helpers.ts
│   ├── lib/                   # Third-party configs
│   │   ├── queryClient.ts    # React Query config
│   │   └── axios.ts          # Axios config
│   └── styles/               # Global styles
│       ├── globals.css
│       └── tailwind.css
├── tests/
│   ├── unit/
│   ├── integration/
│   └── e2e/
├── .env.example
├── .env.local
├── package.json
├── tsconfig.json
├── vite.config.ts
├── tailwind.config.js
└── README.md
```

### Design Patterns

**Component Architecture**:
- **Container/Presenter Pattern**: Separate data logic from presentation
- **Compound Components**: Complex components with multiple sub-components
- **Render Props**: Flexible component composition
- **Custom Hooks**: Reusable stateful logic

**State Management Strategy**:
- **Server State**: TanStack Query (API data, caching)
- **Client State**: Zustand (UI state, user preferences)
- **URL State**: React Router (filters, pagination)
- **Component State**: useState (local UI state)

---

## User Roles & Permissions

### Role Hierarchy

1. **Admin**
   - Full system access
   - Manage multiple clients
   - View all analytics
   - Configure system settings
   - User management

2. **Client Manager**
   - Manage assigned clients
   - Upload leads
   - Configure email campaigns
   - View client analytics
   - Cannot access other clients

3. **Sales Rep** (Future)
   - View assigned leads
   - View email status
   - Basic analytics
   - Read-only client config

### Permission Matrix

| Feature | Admin | Client Manager | Sales Rep |
|---------|-------|----------------|-----------|
| Upload CSV | ✅ | ✅ | ❌ |
| Process Leads | ✅ | ✅ | ❌ |
| View Leads | ✅ | ✅ (own) | ✅ (assigned) |
| Delete Leads | ✅ | ✅ (own) | ❌ |
| Send Emails | ✅ | ✅ (own) | ❌ |
| View Analytics | ✅ | ✅ (own) | ✅ (limited) |
| Configure Client | ✅ | ✅ (own) | ❌ |
| Manage Users | ✅ | ❌ | ❌ |

---

## Page Specifications

### 1. Dashboard (Home Page)

**Route**: `/dashboard`
**Access**: All authenticated users

**Purpose**: Overview of key metrics and quick actions

**Layout Sections**:

1. **Header Bar** (Fixed)
   - Client selector dropdown (if multi-client)
   - Global search
   - Notifications bell
   - User profile menu

2. **Stats Grid** (4 cards)
   - Total Leads (with trend ↑↓)
   - Emails Sent (with percentage of total)
   - Reply Rate (with visual indicator)
   - Pending Actions (requires attention count)

3. **Quick Actions Panel**
   - "Upload Leads" button (opens modal)
   - "Process Pending Leads" button
   - "Send Email Campaign" button
   - "Schedule Automation" button

4. **Recent Activity Timeline**
   - Last 10 activities (lead uploads, emails sent, replies received)
   - Timestamp and actor
   - Click to view details

5. **Email Performance Chart**
   - Line chart: Emails sent vs. Replies over time
   - Date range selector (7d, 30d, 90d, custom)
   - Export to CSV button

6. **Top Performing Emails** (Table)
   - Subject line
   - Reply rate
   - Sent count
   - Quick preview action

**API Endpoints**:
```typescript
GET /api/v1/health/stats/{client_id}       // Stats cards
GET /api/v1/emails/stats?client_id=X       // Email stats
GET /api/v1/emails?limit=10&sort=desc      // Recent emails
```

**Components**:
- `<StatCard />` - Reusable metric card
- `<ActivityTimeline />` - Activity feed
- `<EmailPerformanceChart />` - Recharts line chart
- `<TopEmailsTable />` - Email performance table

---

### 2. Leads Management

#### 2.1 Leads List (`/leads`)

**Purpose**: Browse, filter, and manage leads

**Features**:
- **Data Table** (TanStack Table)
  - Columns: Name, Company, Role, Email, Status, Created Date, Actions
  - Sortable columns
  - Column visibility toggle
  - Sticky header on scroll

- **Filters & Search**
  - Full-text search across name, company, email
  - Status filter (new, processed, error, all)
  - Date range filter
  - Industry filter (if enrichment data available)
  - Clear all filters button

- **Pagination**
  - Server-side pagination
  - Page size selector (20, 50, 100, 500)
  - Total count display
  - Jump to page

- **Bulk Actions**
  - Select all / deselect all
  - Bulk delete
  - Bulk process (generate emails)
  - Bulk export to CSV

- **Actions Per Row**
  - View details (modal or navigation)
  - Edit email address
  - Delete lead
  - Process lead (if not processed)
  - View generated email

**API Endpoints**:
```typescript
GET /api/v1/leads?client_id=X&skip=0&limit=100&status=pending
DELETE /api/v1/leads/{lead_id}?client_id=X
PUT /api/v1/leads/{lead_id}/email?client_id=X&new_email=...
POST /api/v1/leads/process (batch processing)
```

**State Management**:
```typescript
// React Query
const { data, isLoading, error } = useQuery({
  queryKey: ['leads', filters, pagination],
  queryFn: () => leadsService.getLeads(filters, pagination)
})

// URL State for filters
const [searchParams, setSearchParams] = useSearchParams()
```

---

#### 2.2 Lead Upload (`/leads/upload`)

**Purpose**: Import leads from CSV files

**UI Flow**:

1. **Upload Zone**
   - Drag & drop area
   - File input button
   - Supported formats: CSV
   - File size limit: 10MB
   - Preview icon and filename after upload

2. **Column Mapping** (Auto-detect + Manual Override)
   - Show CSV columns on left
   - Map to system fields on right
   - Required fields highlighted in red
   - Optional enrichment fields in blue
   - Preview first 5 rows

   **Mappable Fields**:
   - Company Name (required) ← "Company Name"
   - Website (required) ← "Website"
   - Contact Name ← "First Name" + "Last Name"
   - Email ← "Email"
   - Role/Title ← "Title"
   - Industry ← "Industry"
   - Employee Count ← "# Employees"
   - Revenue ← "Annual Revenue"
   - LinkedIn ← "Person Linkedin Url"
   - Seniority ← "Seniority"

3. **Import Settings**
   - Client selection (if admin)
   - De-duplication strategy:
     - Skip duplicates (default)
     - Overwrite existing
     - Create duplicates
   - Auto-process after import (checkbox)

4. **Confirmation & Progress**
   - Summary: X leads to import, Y duplicates found
   - Confirm button
   - Progress bar during upload
   - Success/error summary after completion
   - View imported leads button

**API Endpoint**:
```typescript
POST /api/v1/leads/upload-csv
  - multipart/form-data
  - file: CSV file
  - client_id: integer
```

**Validation**:
- CSV format validation
- Required columns check
- Email format validation
- URL format validation for websites

---

#### 2.3 Lead Detail (`/leads/:id`)

**Purpose**: View and edit single lead details

**Sections**:

1. **Lead Info Card**
   - Name (editable)
   - Company (editable)
   - Role/Title (editable)
   - Email (editable with validation)
   - Website (link)
   - Status badge
   - Created date
   - Last updated date

2. **Enrichment Data** (if available)
   - Industry
   - Company size
   - Revenue
   - Technologies used
   - LinkedIn profiles
   - Seniority level

3. **Research Hook**
   - Scraped website content preview
   - Research timestamp
   - Re-scrape button

4. **Generated Emails Timeline**
   - All emails generated for this lead
   - Subject, body preview
   - Status (pending, sent, replied, failed)
   - Sent timestamp
   - Reply timestamp (if applicable)
   - Actions: View, Edit, Regenerate, Delete

5. **Activity Log**
   - Chronological activity history
   - Lead created, updated, processed
   - Emails generated, sent, replied

**API Endpoints**:
```typescript
GET /api/v1/leads/{lead_id}?client_id=X
PUT /api/v1/leads/{lead_id}/email?client_id=X&new_email=...
DELETE /api/v1/leads/{lead_id}?client_id=X
```

---

### 3. Email Management

#### 3.1 Emails List (`/emails`)

**Purpose**: Browse and manage generated emails

**Features**:

- **Data Table**
  - Columns: Lead Name, Company, Subject, Status, Sent Date, Reply, Actions
  - Color-coded status badges:
    - Pending (gray)
    - Sent (blue)
    - Replied (green)
    - Failed (red)
    - Bounced (orange)

- **Filters**
  - Status filter (multi-select)
  - Date range filter
  - Lead search
  - Has reply (yes/no toggle)

- **Preview Panel** (Side drawer)
  - Click email row to open preview
  - Subject line
  - Email body (formatted)
  - Research hook used
  - Metadata (created, sent, reply date)
  - Actions: Edit, Send, Regenerate, Delete

- **Bulk Actions**
  - Select pending emails
  - Bulk send (with confirmation)
  - Bulk delete
  - Bulk regenerate

**API Endpoints**:
```typescript
GET /api/v1/emails?client_id=X&status=pending&skip=0&limit=100
GET /api/v1/emails/{email_id}?client_id=X
POST /api/v1/emails/{email_id}/regenerate?client_id=X
DELETE /api/v1/emails/{email_id}?client_id=X
PUT /api/v1/emails/{email_id}/status?client_id=X&status=pending
```

---

#### 3.2 Email Detail (`/emails/:id`)

**Purpose**: View, edit, and manage individual email

**Sections**:

1. **Email Header**
   - Lead info (name, company, email)
   - Status badge
   - Action buttons: Send, Regenerate, Delete
   - Back to list button

2. **Email Composer** (Editable)
   - Subject line input
   - Rich text editor for body
     - Basic formatting (bold, italic, links)
     - No images (plain text focus)
     - Preview mode toggle
   - Save changes button
   - Discard changes button

3. **Email Metadata**
   - Created timestamp
   - Last updated timestamp
   - Sent timestamp (if sent)
   - Reply received timestamp (if replied)
   - Research hook preview
   - Generation settings used

4. **Send Configuration** (if not sent)
   - Send immediately
   - Schedule for later (date/time picker)
   - Add to automation queue

5. **Reply Thread** (if replied)
   - Show reply content
   - Reply timestamp
   - Sender email
   - Quick reply button (opens email client)

**API Endpoints**:
```typescript
GET /api/v1/emails/{email_id}?client_id=X
POST /api/v1/emails/{email_id}/regenerate?client_id=X&new_subject=...
PUT /api/v1/emails/{email_id}/status?client_id=X&status=sent
```

---

### 4. Email Automation

#### 4.1 Automation Campaigns (`/automation`)

**Purpose**: Manage automated email campaigns

**Features**:

- **Campaign Cards Grid**
  - Campaign name
  - Status (active, paused, completed)
  - Progress bar (X/Y emails sent)
  - Reply rate
  - Next scheduled run
  - Quick actions: Pause, Resume, Edit, Delete

- **Create Campaign Button**
  - Opens campaign builder wizard

- **Campaign Filters**
  - Status filter
  - Date created filter
  - Client filter (if admin)

**API Endpoints**:
```typescript
// Custom endpoint (needs to be created)
GET /api/v1/automation/campaigns?client_id=X
POST /api/v1/automation/campaigns
PUT /api/v1/automation/campaigns/{id}
DELETE /api/v1/automation/campaigns/{id}
```

---

#### 4.2 Campaign Builder (`/automation/new`)

**Purpose**: Create automated email sending campaigns

**Wizard Steps**:

**Step 1: Campaign Settings**
- Campaign name
- Description
- Client selection (if admin)

**Step 2: Email Selection**
- Select pending emails to include
- Filter by lead, date, status
- Preview selected count
- Estimated sending duration

**Step 3: Sending Schedule**
- Batch size (1-50 emails per batch)
- Delay between emails (1-300 seconds)
- Start date/time
- End date/time (optional)
- Daily sending window (e.g., 9AM-5PM)
- Days of week to send

**Step 4: Follow-up Configuration**
- Enable follow-ups (toggle)
- Days to wait before follow-up (1-30)
- Maximum follow-ups (1-5)
- Follow-up batch size

**Step 5: Reply Handling**
- Enable reply checking (toggle)
- Check frequency (hourly, daily)
- Auto-stop campaign on reply (toggle)
- Notification on reply (toggle)

**Step 6: Review & Launch**
- Summary of all settings
- Estimated completion date
- Back/Edit buttons
- Launch campaign button

**API Endpoint**:
```typescript
POST /api/v1/automation/run-cycle
  - client_id
  - send_count
  - check_replies
  - send_followups
  - delay_seconds
  - run_in_background
```

---

### 5. Analytics Dashboard

**Route**: `/analytics`
**Access**: All authenticated users

**Purpose**: Comprehensive email performance analytics

**Sections**:

1. **Key Metrics Row** (4 cards)
   - Total Emails Sent
   - Average Reply Rate (with benchmark)
   - Total Leads Contacted
   - Active Campaigns

2. **Email Performance Chart**
   - Multi-line chart:
     - Emails sent (blue line)
     - Replies received (green line)
     - Bounces (red line)
   - Date range selector
   - Granularity selector (daily, weekly, monthly)

3. **Reply Rate Funnel**
   - Visual funnel chart:
     - Leads imported → Emails generated → Emails sent → Replies received → Conversions
   - Conversion percentages at each stage

4. **Top Performing Emails Table**
   - Subject line
   - Send count
   - Reply count
   - Reply rate (%)
   - Average time to reply
   - Actions: View, Clone

5. **Campaign Performance Table**
   - Campaign name
   - Status
   - Emails sent
   - Reply rate
   - Completion %
   - Started date
   - Actions: View details

6. **Industry Breakdown** (if enrichment data)
   - Pie chart of leads by industry
   - Reply rates per industry
   - Best performing industries

**API Endpoints**:
```typescript
GET /api/v1/emails/stats?client_id=X
GET /api/v1/emails?client_id=X&status=sent
GET /api/v1/emails?client_id=X&status=sent&reply_received=true
```

**Visualizations**:
- Recharts for all charts
- Export data to CSV/PDF
- Shareable dashboard links

---

### 6. Settings

#### 6.1 Client Configuration (`/settings/client`)

**Purpose**: Configure client-specific settings

**Sections**:

1. **Client Profile**
   - Client name
   - Value proposition (textarea)
   - Industry
   - Target market description

2. **Email Persona**
   - Email writing style (textarea)
   - Tone selector (Friendly, Professional, Casual, Formal)
   - Sample output preview

3. **Email Settings**
   - Default sender name
   - Sender email address
   - Reply-to email
   - Email signature (rich text)

4. **SMTP Configuration**
   - SMTP server (default: smtp.zoho.com)
   - SMTP port (default: 587)
   - SMTP username (Zoho email)
   - SMTP password (app-specific password)
   - Test connection button

5. **IMAP Configuration**
   - IMAP server (default: imap.zoho.com)
   - IMAP port (default: 993)
   - IMAP username
   - IMAP password
   - Test connection button

6. **Generation Settings**
   - OpenAI API key
   - Model selection (GPT-4, GPT-3.5)
   - Temperature (0.0 - 1.0 slider)
   - Max tokens (slider)

7. **Save Configuration**
   - Save button
   - Test & Save button (validates SMTP/IMAP)
   - Reset to defaults

**Validation**:
- Required fields check
- Email format validation
- SMTP/IMAP connection testing
- API key validation

---

#### 6.2 User Profile (`/settings/profile`)

**Purpose**: Manage user account settings

**Sections**:

1. **Personal Information**
   - Full name
   - Email address
   - Profile photo upload
   - Time zone selector

2. **Password Change**
   - Current password
   - New password
   - Confirm password
   - Password strength indicator

3. **Notification Preferences**
   - Email notifications (toggle)
   - Reply notifications (toggle)
   - Campaign completion notifications (toggle)
   - Weekly summary email (toggle)

4. **API Access** (for developers)
   - Generate API key
   - View API documentation link
   - Rate limits display

---

### 7. Authentication Pages

#### 7.1 Login (`/login`)

**Layout**: Centered card on branded background

**Form Fields**:
- Email address
- Password
- Remember me (checkbox)
- Forgot password link

**Actions**:
- Login button
- "Don't have an account? Sign up"

**Features**:
- Form validation (Zod schema)
- Error handling (invalid credentials, server errors)
- Loading state
- Redirect to dashboard on success

---

#### 7.2 Register (`/register`)

**Layout**: Centered card on branded background

**Form Fields**:
- Full name
- Email address
- Password
- Confirm password
- Terms & conditions (checkbox)

**Actions**:
- Create account button
- "Already have an account? Login"

**Features**:
- Real-time validation
- Password strength indicator
- Email availability check
- Success redirect to dashboard

---

## Component Library

### Core UI Components (shadcn/ui)

#### Buttons
```typescript
<Button variant="default | destructive | outline | ghost" size="sm | md | lg">
  Text
</Button>
```

#### Cards
```typescript
<Card>
  <CardHeader>
    <CardTitle>Title</CardTitle>
    <CardDescription>Description</CardDescription>
  </CardHeader>
  <CardContent>Content</CardContent>
  <CardFooter>Footer</CardFooter>
</Card>
```

#### Data Table
```typescript
<DataTable
  columns={columns}
  data={data}
  pagination={true}
  onRowClick={(row) => navigate(`/leads/${row.id}`)}
/>
```

#### Forms
```typescript
<Form {...form}>
  <FormField
    name="email"
    control={form.control}
    render={({ field }) => (
      <FormItem>
        <FormLabel>Email</FormLabel>
        <FormControl>
          <Input {...field} type="email" />
        </FormControl>
        <FormMessage />
      </FormItem>
    )}
  />
</Form>
```

### Custom Components

#### StatCard
```typescript
<StatCard
  title="Total Leads"
  value={1234}
  change={+12.5}  // percentage change
  trend="up"
  icon={<Users />}
  color="blue"
/>
```

#### EmailPreview
```typescript
<EmailPreview
  email={emailData}
  onEdit={() => {}}
  onSend={() => {}}
  onDelete={() => {}}
/>
```

#### LeadUploadWizard
```typescript
<LeadUploadWizard
  onComplete={(result) => showToast(result.message)}
  onCancel={() => closeModal()}
/>
```

#### CampaignBuilder
```typescript
<CampaignBuilder
  mode="create | edit"
  campaignId={id}
  onSave={(campaign) => {}}
  onCancel={() => {}}
/>
```

---

## User Workflows

### Workflow 1: Import and Process Leads

1. User navigates to **Leads → Upload CSV**
2. Drags CSV file or clicks upload button
3. System auto-detects columns and maps to fields
4. User reviews mapping and adjusts if needed
5. User checks "Auto-process after import"
6. Clicks "Import Leads"
7. Progress bar shows upload status
8. Success message shows: "50 leads imported, 45 new, 5 duplicates skipped"
9. System automatically starts processing (web scraping + email generation)
10. User sees processing status in leads list
11. Emails appear in **Emails** tab as they're generated

**Duration**: ~30 seconds for 50 leads

---

### Workflow 2: Review and Edit Generated Emails

1. User navigates to **Emails** tab
2. Filters by status "Pending"
3. Clicks on an email row to preview
4. Reviews email content in side panel
5. If satisfied, clicks "Send"
6. If needs editing, clicks "Edit"
7. Email detail page opens with editable composer
8. User edits subject or body
9. Clicks "Save Changes"
10. Clicks "Send Now" or "Schedule for Later"
11. Email status changes to "Sent"
12. User sees confirmation toast

**Duration**: ~1-2 minutes per email

---

### Workflow 3: Launch Automated Campaign

1. User navigates to **Automation** tab
2. Clicks "Create Campaign"
3. **Step 1**: Enters campaign name and description
4. **Step 2**: Selects pending emails to include (filter by date, lead)
5. **Step 3**: Configures sending schedule:
   - Batch size: 10 emails
   - Delay: 60 seconds between batches
   - Start: Tomorrow 9 AM
   - Daily window: 9 AM - 5 PM
6. **Step 4**: Enables follow-ups:
   - Wait 3 days after send
   - Maximum 2 follow-ups
7. **Step 5**: Enables reply checking:
   - Check hourly
   - Auto-stop on reply
8. **Step 6**: Reviews summary and clicks "Launch Campaign"
9. Campaign starts automatically at scheduled time
10. User monitors progress in campaigns list
11. Receives notifications for replies

**Duration**: ~5 minutes to set up

---

### Workflow 4: Monitor Campaign Performance

1. User navigates to **Analytics** dashboard
2. Selects date range (last 30 days)
3. Reviews key metrics cards:
   - 500 emails sent
   - 15% reply rate
   - 250 leads contacted
4. Examines email performance chart showing daily sends vs. replies
5. Scrolls to "Top Performing Emails" table
6. Clicks on best email to view full content
7. Clicks "Clone" to reuse successful email template
8. Checks "Campaign Performance" table
9. Clicks on active campaign to see detailed analytics
10. Exports report to CSV for sharing

**Duration**: ~3-5 minutes

---

## API Integration

### API Client Setup

**Axios Instance Configuration**:

```typescript
// src/lib/axios.ts
import axios from 'axios'

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor (add auth token)
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('auth_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// Response interceptor (error handling)
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Redirect to login
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export default apiClient
```

---

### API Service Layer

**Leads Service**:

```typescript
// src/services/leads.service.ts
import apiClient from '@/lib/axios'
import type { Lead, LeadFilters, LeadImportResult } from '@/types/lead.types'

export const leadsService = {
  // Get leads with filters and pagination
  getLeads: async (
    clientId: number,
    filters: LeadFilters,
    pagination: { skip: number; limit: number }
  ): Promise<Lead[]> => {
    const { data } = await apiClient.get('/leads', {
      params: {
        client_id: clientId,
        ...filters,
        ...pagination,
      },
    })
    return data
  },

  // Get single lead
  getLead: async (leadId: number, clientId: number): Promise<Lead> => {
    const { data } = await apiClient.get(`/leads/${leadId}`, {
      params: { client_id: clientId },
    })
    return data
  },

  // Upload CSV
  uploadCSV: async (
    file: File,
    clientId: number
  ): Promise<LeadImportResult> => {
    const formData = new FormData()
    formData.append('file', file)

    const { data } = await apiClient.post('/leads/upload-csv', formData, {
      params: { client_id: clientId },
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return data
  },

  // Process leads (batch)
  processLeads: async (
    clientId: number,
    mode: 'batch',
    batchSize: number
  ): Promise<any> => {
    const { data } = await apiClient.post('/leads/process', {
      client_id: clientId,
      mode,
      batch_size: batchSize,
    })
    return data
  },

  // Delete lead
  deleteLead: async (leadId: number, clientId: number): Promise<void> => {
    await apiClient.delete(`/leads/${leadId}`, {
      params: { client_id: clientId },
    })
  },

  // Update lead email
  updateLeadEmail: async (
    leadId: number,
    clientId: number,
    newEmail: string
  ): Promise<Lead> => {
    const { data } = await apiClient.put(`/leads/${leadId}/email`, null, {
      params: { client_id: clientId, new_email: newEmail },
    })
    return data
  },
}
```

**Emails Service**:

```typescript
// src/services/emails.service.ts
import apiClient from '@/lib/axios'
import type { Email, EmailFilters, EmailStats } from '@/types/email.types'

export const emailsService = {
  // Get emails with filters
  getEmails: async (
    clientId: number,
    filters: EmailFilters,
    pagination: { skip: number; limit: number }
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
    const { data } = await apiClient.get(`/emails/${emailId}`, {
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
    const { data } = await apiClient.post(
      `/emails/${emailId}/regenerate`,
      null,
      {
        params: { client_id: clientId, new_subject: newSubject },
      }
    )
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
```

**Automation Service**:

```typescript
// src/services/automation.service.ts
import apiClient from '@/lib/axios'
import type {
  SendEmailsRequest,
  CheckRepliesRequest,
  SendFollowupsRequest,
  AutomationCycleRequest,
} from '@/types/automation.types'

export const automationService = {
  // Send emails in batch
  sendEmails: async (request: SendEmailsRequest): Promise<any> => {
    const { data } = await apiClient.post('/automation/send', request)
    return data
  },

  // Check replies
  checkReplies: async (request: CheckRepliesRequest): Promise<any> => {
    const { data } = await apiClient.post('/automation/check-replies', request)
    return data
  },

  // Send follow-ups
  sendFollowups: async (request: SendFollowupsRequest): Promise<any> => {
    const { data } = await apiClient.post(
      '/automation/send-followups',
      request
    )
    return data
  },

  // Run automation cycle
  runAutomationCycle: async (request: AutomationCycleRequest): Promise<any> => {
    const { data } = await apiClient.post('/automation/run-cycle', null, {
      params: request,
    })
    return data
  },
}
```

---

### React Query Hooks

**Custom Hook for Leads**:

```typescript
// src/hooks/useLeads.ts
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { leadsService } from '@/services/leads.service'
import { toast } from 'react-hot-toast'

export const useLeads = (clientId: number, filters = {}, pagination = {}) => {
  return useQuery({
    queryKey: ['leads', clientId, filters, pagination],
    queryFn: () => leadsService.getLeads(clientId, filters, pagination),
    staleTime: 30000, // 30 seconds
  })
}

export const useDeleteLead = () => {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({ leadId, clientId }: { leadId: number; clientId: number }) =>
      leadsService.deleteLead(leadId, clientId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['leads'] })
      toast.success('Lead deleted successfully')
    },
    onError: () => {
      toast.error('Failed to delete lead')
    },
  })
}

export const useUploadLeads = () => {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({ file, clientId }: { file: File; clientId: number }) =>
      leadsService.uploadCSV(file, clientId),
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ['leads'] })
      toast.success(
        `Imported ${data.total_leads} leads (${data.new_leads} new, ${data.duplicates_skipped} duplicates skipped)`
      )
    },
    onError: () => {
      toast.error('Failed to upload CSV')
    },
  })
}
```

---

## UI/UX Design Guidelines

### Design System

**Color Palette**:

```css
/* Primary Colors */
--primary-blue: #3b82f6;      /* Buttons, links, primary actions */
--primary-blue-dark: #1e40af; /* Hover states */
--primary-blue-light: #93c5fd; /* Backgrounds, accents */

/* Semantic Colors */
--success-green: #10b981;     /* Success states, reply badges */
--warning-yellow: #f59e0b;    /* Warning states, pending badges */
--error-red: #ef4444;         /* Error states, failed badges */
--info-blue: #06b6d4;         /* Info messages, sent badges */

/* Neutral Colors */
--gray-50: #f9fafb;           /* Backgrounds */
--gray-100: #f3f4f6;          /* Card backgrounds */
--gray-200: #e5e7eb;          /* Borders */
--gray-300: #d1d5db;          /* Disabled states */
--gray-700: #374151;          /* Body text */
--gray-900: #111827;          /* Headings */
```

**Typography**:

```css
/* Font Family */
font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;

/* Font Sizes */
--text-xs: 0.75rem;   /* 12px - Small labels */
--text-sm: 0.875rem;  /* 14px - Body text */
--text-base: 1rem;    /* 16px - Default */
--text-lg: 1.125rem;  /* 18px - Large text */
--text-xl: 1.25rem;   /* 20px - Card titles */
--text-2xl: 1.5rem;   /* 24px - Page headings */
--text-3xl: 1.875rem; /* 30px - Dashboard title */

/* Font Weights */
--font-normal: 400;
--font-medium: 500;
--font-semibold: 600;
--font-bold: 700;
```

**Spacing Scale** (Tailwind-based):

```
0.5 = 2px
1 = 4px
2 = 8px
3 = 12px
4 = 16px
5 = 20px
6 = 24px
8 = 32px
10 = 40px
12 = 48px
16 = 64px
```

---

### Component Styling Guidelines

**Buttons**:
- Primary: Blue background, white text
- Secondary: Gray outline, dark text
- Destructive: Red background, white text
- Icon buttons: 40x40px minimum touch target
- Loading state: Spinner + disabled appearance

**Cards**:
- White background
- 1px gray border
- 4px border radius
- 4px shadow on hover
- 16px padding

**Tables**:
- Sticky header on scroll
- Zebra striping (alternating row colors)
- Hover state: light blue background
- Action buttons: right-aligned

**Forms**:
- Label above input
- Error messages below input (red text)
- Required fields marked with asterisk
- Focus state: blue border + shadow

**Badges**:
- Small pill shape
- Color-coded by status:
  - Pending: gray
  - Sent: blue
  - Replied: green
  - Failed: red
  - Bounced: orange

---

### Responsive Design

**Breakpoints**:

```typescript
// Tailwind breakpoints
sm: 640px   // Small devices (phones)
md: 768px   // Medium devices (tablets)
lg: 1024px  // Large devices (laptops)
xl: 1280px  // Extra large devices (desktops)
2xl: 1536px // Ultra wide screens
```

**Mobile-First Approach**:

- Start with mobile layout (320px width)
- Add complexity as screen size increases
- Stack cards vertically on mobile
- Side-by-side on tablet/desktop
- Hide non-essential columns in tables on mobile
- Hamburger menu for navigation on mobile

**Touch Targets**:
- Minimum 44x44px for all interactive elements
- Larger spacing between buttons on mobile
- Swipe gestures for table rows

---

### Accessibility

**WCAG 2.1 AA Compliance**:

✅ Color contrast ratio ≥ 4.5:1 for text
✅ All interactive elements keyboard accessible
✅ Focus indicators visible
✅ ARIA labels for screen readers
✅ Semantic HTML (headings hierarchy)
✅ Alt text for all images
✅ Form labels associated with inputs

**Implementation**:

```tsx
// Keyboard navigation
<button onKeyDown={(e) => e.key === 'Enter' && handleAction()}>
  Action
</button>

// ARIA labels
<button aria-label="Delete lead" onClick={handleDelete}>
  <TrashIcon />
</button>

// Screen reader announcements
<div role="status" aria-live="polite">
  {successMessage}
</div>
```

---

## State Management

### Zustand Stores

**Auth Store**:

```typescript
// src/stores/authStore.ts
import { create } from 'zustand'
import { persist } from 'zustand/middleware'

interface AuthState {
  user: User | null
  token: string | null
  isAuthenticated: boolean
  login: (email: string, password: string) => Promise<void>
  logout: () => void
  setUser: (user: User) => void
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      token: null,
      isAuthenticated: false,

      login: async (email, password) => {
        const response = await authService.login(email, password)
        set({
          user: response.user,
          token: response.token,
          isAuthenticated: true,
        })
        localStorage.setItem('auth_token', response.token)
      },

      logout: () => {
        set({ user: null, token: null, isAuthenticated: false })
        localStorage.removeItem('auth_token')
      },

      setUser: (user) => set({ user }),
    }),
    {
      name: 'auth-storage',
    }
  )
)
```

**UI Store** (global UI state):

```typescript
// src/stores/uiStore.ts
import { create } from 'zustand'

interface UIState {
  selectedClientId: number | null
  sidebarOpen: boolean
  theme: 'light' | 'dark'
  setSelectedClientId: (id: number) => void
  toggleSidebar: () => void
  setTheme: (theme: 'light' | 'dark') => void
}

export const useUIStore = create<UIState>((set) => ({
  selectedClientId: null,
  sidebarOpen: true,
  theme: 'light',

  setSelectedClientId: (id) => set({ selectedClientId: id }),
  toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen })),
  setTheme: (theme) => set({ theme }),
}))
```

---

### React Query Configuration

```typescript
// src/lib/queryClient.ts
import { QueryClient } from '@tanstack/react-query'

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 2,
      staleTime: 30000, // 30 seconds
      cacheTime: 300000, // 5 minutes
      refetchOnWindowFocus: false,
      refetchOnReconnect: true,
    },
    mutations: {
      retry: 1,
    },
  },
})
```

---

## Authentication & Security

### Authentication Flow

1. **Login**:
   - User enters email + password
   - POST `/auth/login` (needs to be implemented)
   - Receive JWT token
   - Store token in localStorage + Zustand
   - Redirect to dashboard

2. **Session Persistence**:
   - Check localStorage for token on app load
   - Validate token with backend
   - If valid, restore user session
   - If invalid, redirect to login

3. **Logout**:
   - Clear localStorage
   - Clear Zustand store
   - Redirect to login

### Protected Routes

```typescript
// src/components/ProtectedRoute.tsx
import { Navigate } from 'react-router-dom'
import { useAuthStore } from '@/stores/authStore'

export const ProtectedRoute = ({ children }: { children: React.ReactNode }) => {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated)

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }

  return <>{children}</>
}

// Usage in routes
<Route
  path="/dashboard"
  element={
    <ProtectedRoute>
      <Dashboard />
    </ProtectedRoute>
  }
/>
```

### Security Best Practices

✅ **XSS Protection**: Sanitize all user inputs
✅ **CSRF Protection**: CSRF tokens for state-changing requests
✅ **Secure Storage**: Sensitive data in httpOnly cookies (if possible)
✅ **Input Validation**: Client-side + server-side validation
✅ **Rate Limiting**: Prevent brute force attacks
✅ **HTTPS Only**: Enforce secure connections
✅ **Content Security Policy**: Restrict resource loading

---

## Performance Requirements

### Target Metrics

| Metric | Target | Measurement |
|--------|--------|-------------|
| First Contentful Paint (FCP) | < 1.5s | Lighthouse |
| Largest Contentful Paint (LCP) | < 2.5s | Lighthouse |
| Time to Interactive (TTI) | < 3.5s | Lighthouse |
| Cumulative Layout Shift (CLS) | < 0.1 | Lighthouse |
| Bundle Size (gzipped) | < 250KB | Webpack analyzer |
| API Response Time (p95) | < 500ms | Backend monitoring |

### Optimization Strategies

**Code Splitting**:
```typescript
// Lazy load pages
const Dashboard = lazy(() => import('./pages/Dashboard'))
const LeadsList = lazy(() => import('./pages/Leads/LeadsList'))

// Route-based splitting
<Route path="/dashboard" element={<Suspense fallback={<Loading />}><Dashboard /></Suspense>} />
```

**Image Optimization**:
- Use WebP format
- Lazy load images below fold
- Responsive images with srcset
- CDN for static assets

**Caching Strategy**:
- React Query for API caching (30s default)
- Service Worker for offline support
- LocalStorage for user preferences
- IndexedDB for large datasets (optional)

**Bundle Optimization**:
- Tree shaking
- Minification
- Gzip compression
- Remove unused dependencies

---

## Development Roadmap

### Phase 1: Foundation (Weeks 1-2)

**Week 1**:
- [ ] Project setup (Vite + React + TypeScript)
- [ ] Install dependencies (shadcn/ui, React Query, Zustand)
- [ ] Configure Tailwind CSS
- [ ] Set up folder structure
- [ ] Create basic layout components (Header, Sidebar, Footer)
- [ ] Implement authentication pages (Login, Register)
- [ ] Set up routing (React Router)

**Week 2**:
- [ ] Build auth flow (login, logout, protected routes)
- [ ] Create API service layer (Axios setup)
- [ ] Implement global error handling
- [ ] Build UI component library (buttons, cards, inputs)
- [ ] Create loading states and skeletons
- [ ] Set up React Query

---

### Phase 2: Core Features (Weeks 3-5)

**Week 3: Leads Management**
- [ ] Leads list page with table
- [ ] Filters and search functionality
- [ ] Pagination
- [ ] Lead detail page
- [ ] CSV upload wizard
- [ ] Column mapping interface
- [ ] Lead processing status indicators

**Week 4: Email Management**
- [ ] Emails list page with table
- [ ] Email preview panel
- [ ] Email detail page with composer
- [ ] Email editing functionality
- [ ] Regenerate email feature
- [ ] Send email action
- [ ] Email status badges

**Week 5: Dashboard & Analytics**
- [ ] Dashboard page layout
- [ ] Stats cards with metrics
- [ ] Email performance chart
- [ ] Recent activity timeline
- [ ] Top performing emails table
- [ ] Analytics dashboard page
- [ ] Funnel visualization

---

### Phase 3: Automation (Weeks 6-7)

**Week 6: Campaign Management**
- [ ] Campaigns list page
- [ ] Campaign card components
- [ ] Campaign filters
- [ ] Campaign status indicators

**Week 7: Campaign Builder**
- [ ] Multi-step wizard UI
- [ ] Email selection interface
- [ ] Sending schedule configuration
- [ ] Follow-up settings
- [ ] Reply handling settings
- [ ] Campaign review and launch
- [ ] Progress tracking

---

### Phase 4: Polish & Testing (Week 8)

- [ ] Settings pages (Client config, Profile)
- [ ] Responsive design improvements
- [ ] Accessibility audit and fixes
- [ ] Performance optimization
- [ ] Unit tests for critical components
- [ ] E2E tests for main workflows
- [ ] Bug fixes
- [ ] Documentation

---

### Phase 5: Deployment (Week 9)

- [ ] Production build optimization
- [ ] Environment configuration
- [ ] Deployment setup (Vercel, Netlify, or AWS)
- [ ] CI/CD pipeline (GitHub Actions)
- [ ] Monitoring setup (Sentry for errors)
- [ ] Analytics setup (Google Analytics or Plausible)
- [ ] User acceptance testing
- [ ] Launch 🚀

---

## Appendix

### Environment Variables

```env
# .env.example

# API Configuration
VITE_API_BASE_URL=http://localhost:8001/api/v1

# Authentication
VITE_JWT_SECRET=your-secret-key

# Feature Flags
VITE_ENABLE_ANALYTICS=true
VITE_ENABLE_DARK_MODE=false

# External Services
VITE_SENTRY_DSN=https://...
VITE_GA_TRACKING_ID=UA-...
```

---

### TypeScript Types Reference

**Lead Types**:

```typescript
// src/types/lead.types.ts
export interface Lead {
  id: number
  client_id: number
  name: string | null
  role: string | null
  company_name: string
  company_website: string
  email: string | null
  status: 'new' | 'processed' | 'error'
  industry: string | null
  employee_count: string | null
  revenue: string | null
  technologies: string | null
  linkedin: string | null
  seniority: string | null
  created_at: string
  updated_at: string
}

export interface LeadFilters {
  status?: string
  search?: string
  industry?: string
}

export interface LeadImportResult {
  total_leads: number
  new_leads: number
  duplicates_skipped: number
  errors: number
}
```

**Email Types**:

```typescript
// src/types/email.types.ts
export interface Email {
  id: number
  client_id: number
  lead_id: number
  subject: string
  body: string
  research_hook: string | null
  email_status: 'pending' | 'sent' | 'failed' | 'bounced'
  email_sent_at: string | null
  reply_received: boolean
  reply_received_at: string | null
  follow_up_sent: boolean
  follow_up_sent_at: string | null
  created_at: string
  updated_at: string
  leads?: Lead // Nested lead data
}

export interface EmailFilters {
  status?: string
  lead_id?: number
  has_reply?: boolean
}

export interface EmailStats {
  total_emails: number
  pending_count: number
  sent_count: number
  replied_count: number
  failed_count: number
  reply_rate: number
}
```

---

### API Endpoints Reference

**Health & Validation**:
```
GET  /api/v1/health
POST /api/v1/health/preflight/{client_id}
GET  /api/v1/health/stats/{client_id}
```

**Leads**:
```
GET    /api/v1/leads?client_id=X&skip=0&limit=100&status=pending
GET    /api/v1/leads/{lead_id}?client_id=X
DELETE /api/v1/leads/{lead_id}?client_id=X
PUT    /api/v1/leads/{lead_id}/email?client_id=X&new_email=...
POST   /api/v1/leads/upload-csv
POST   /api/v1/leads/process
```

**Emails**:
```
GET    /api/v1/emails?client_id=X&skip=0&limit=100&status=pending
GET    /api/v1/emails/{email_id}?client_id=X
DELETE /api/v1/emails/{email_id}?client_id=X
POST   /api/v1/emails/{email_id}/regenerate?client_id=X
PUT    /api/v1/emails/{email_id}/status?client_id=X&status=sent
GET    /api/v1/emails/stats?client_id=X
```

**Automation**:
```
POST /api/v1/automation/send
POST /api/v1/automation/check-replies
POST /api/v1/automation/send-followups
POST /api/v1/automation/run-cycle
```

---

## Conclusion

This specification provides a complete blueprint for building a modern, scalable frontend application for the B2B Lead Generation & Email Automation platform. The architecture emphasizes:

✅ **Type Safety** (TypeScript throughout)
✅ **Developer Experience** (Modern tooling, fast dev server)
✅ **User Experience** (Responsive, accessible, performant)
✅ **Maintainability** (Clean architecture, reusable components)
✅ **Scalability** (Optimized bundle, efficient state management)

**Next Steps**:
1. Review and approve specification
2. Set up development environment
3. Begin Phase 1 implementation
4. Iterate based on user feedback

---

**Document Version**: 1.0
**Last Updated**: October 29, 2025
**Author**: AI Specification Team
**Status**: Ready for Development
