# Phase 2: Lead Management Implementation

## Overview
Implement lead management endpoints including CSV upload, lead processing with AI email generation, and CRUD operations.

## Files to Create

### 1. `app/services/lead_service.py`

```python
"""
Lead Processing Service
Handles CSV import, lead enrichment, and email generation using AI
"""

import csv
import io
from typing import List, Dict, Any, Optional
from datetime import datetime
from supabase import Client
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from bs4 import BeautifulSoup
import requests

from app.config import settings
from app.models.lead import Lead, LeadCreate, LeadImportSummary, LeadProcessRequest
from app.models.email import EmailCreate


class LeadService:
    """Service for lead processing and management"""

    def __init__(self, db: Client, llm: ChatOpenAI):
        self.db = db
        self.llm = llm

    async def import_csv(
        self,
        csv_content: str,
        client_id: int
    ) -> LeadImportSummary:
        """
        Import leads from CSV content

        Args:
            csv_content: CSV file content as string
            client_id: Client ID to associate leads with

        Returns:
            LeadImportSummary with import statistics
        """
        csv_reader = csv.DictReader(io.StringIO(csv_content))

        imported = 0
        duplicates = 0
        errors = []

        for row in csv_reader:
            try:
                # Check for duplicate by website
                existing = self.db.table('leads').select('id').eq('client_id', client_id).eq('website', row.get('Website', '')).execute()

                if existing.data:
                    duplicates += 1
                    continue

                # Prepare lead data
                lead_data = {
                    'client_id': client_id,
                    'company_name': row.get('Company Name', row.get('Name', '')),
                    'website': row.get('Website', ''),
                    'contact_name': row.get('Contact Name', ''),
                    'contact_title': row.get('Title', ''),
                    'email': row.get('Email', ''),
                    'phone': row.get('Phone', ''),
                    'linkedin_url': row.get('LinkedIn', ''),
                    'industry': row.get('Industry', ''),
                    'employee_count': row.get('# Employees', ''),
                    'revenue': row.get('Revenue', ''),
                    'location': row.get('Location', ''),
                    'status': 'pending',
                    'created_at': datetime.utcnow().isoformat()
                }

                # Insert lead
                self.db.table('leads').insert(lead_data).execute()
                imported += 1

            except Exception as e:
                errors.append(f"Row {imported + duplicates + 1}: {str(e)}")

        return LeadImportSummary(
            total_rows=imported + duplicates + len(errors),
            imported=imported,
            duplicates=duplicates,
            errors=errors
        )

    async def scrape_website(self, url: str) -> Dict[str, Any]:
        """
        Scrape website for research data

        Args:
            url: Website URL to scrape

        Returns:
            Dictionary with scraped data
        """
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'lxml')

            # Extract key information
            title = soup.title.string if soup.title else ""

            # Get meta description
            meta_desc = ""
            meta_tag = soup.find('meta', attrs={'name': 'description'})
            if meta_tag:
                meta_desc = meta_tag.get('content', '')

            # Get main content (simplified)
            main_text = soup.get_text(separator=' ', strip=True)[:2000]

            return {
                "title": title,
                "description": meta_desc,
                "content": main_text,
                "url": url
            }

        except Exception as e:
            return {
                "error": str(e),
                "url": url
            }

    async def generate_email(
        self,
        lead: Lead,
        research_data: Dict[str, Any],
        client_context: str
    ) -> str:
        """
        Generate personalized email using AI

        Args:
            lead: Lead information
            research_data: Website research data
            client_context: Client's service offering context

        Returns:
            Generated email body
        """
        prompt_template = ChatPromptTemplate.from_messages([
            ("system", """You are an expert B2B email copywriter.
            Generate a personalized cold outreach email based on the provided information.

            Rules:
            - Keep it under 150 words
            - Be specific and personalized based on research
            - Focus on value proposition
            - Include clear call to action
            - Professional but conversational tone
            - No placeholders like [Your Name] - use actual data
            """),
            ("user", """
            Lead Information:
            - Company: {company_name}
            - Contact: {contact_name}
            - Title: {contact_title}
            - Industry: {industry}

            Website Research:
            {research_summary}

            Our Service:
            {client_context}

            Generate a personalized email for {contact_name} at {company_name}.
            Return ONLY the email body as JSON: {{"email_body": "..."}}
            """)
        ])

        research_summary = f"""
        Website: {research_data.get('url', 'N/A')}
        Description: {research_data.get('description', 'N/A')}
        Key Content: {research_data.get('content', 'N/A')[:500]}
        """

        messages = prompt_template.format_messages(
            company_name=lead.company_name,
            contact_name=lead.contact_name or "there",
            contact_title=lead.contact_title or "team member",
            industry=lead.industry or "your industry",
            research_summary=research_summary,
            client_context=client_context
        )

        response = self.llm.invoke(messages)

        # Parse JSON response
        import json
        result = json.loads(response.content)

        return result.get('email_body', '')

    async def process_lead(
        self,
        lead_id: int,
        client_id: int,
        generate_email: bool = True
    ) -> Dict[str, Any]:
        """
        Process a single lead: scrape website and generate email

        Args:
            lead_id: Lead ID to process
            client_id: Client ID for validation
            generate_email: Whether to generate email

        Returns:
            Processing result with generated email
        """
        # Get lead
        lead_result = self.db.table('leads').select('*').eq('id', lead_id).eq('client_id', client_id).execute()

        if not lead_result.data:
            raise ValueError(f"Lead {lead_id} not found")

        lead_data = lead_result.data[0]

        # Scrape website
        research_data = {}
        if lead_data.get('website'):
            research_data = await self.scrape_website(lead_data['website'])

        # Get client context
        client_result = self.db.table('clients').select('service_description').eq('id', client_id).execute()
        client_context = client_result.data[0].get('service_description', '') if client_result.data else ''

        email_body = None

        if generate_email:
            # Generate email
            lead = Lead(**lead_data)
            email_body = await self.generate_email(lead, research_data, client_context)

            # Create email record
            email_data = {
                'lead_id': lead_id,
                'client_id': client_id,
                'subject': f"Quick question about {lead_data['company_name']}'s growth",
                'body': email_body,
                'status': 'pending',
                'created_at': datetime.utcnow().isoformat()
            }

            email_result = self.db.table('emails').insert(email_data).execute()

            # Update lead status
            self.db.table('leads').update({'status': 'processed'}).eq('id', lead_id).execute()

        return {
            'lead_id': lead_id,
            'company_name': lead_data['company_name'],
            'research_data': research_data,
            'email_generated': email_body is not None,
            'email_body': email_body
        }

    async def process_batch(
        self,
        client_id: int,
        batch_size: int = 10,
        status_filter: str = 'pending'
    ) -> List[Dict[str, Any]]:
        """
        Process multiple leads in batch

        Args:
            client_id: Client ID
            batch_size: Number of leads to process
            status_filter: Lead status to filter by

        Returns:
            List of processing results
        """
        # Get pending leads
        leads_result = self.db.table('leads').select('id').eq('client_id', client_id).eq('status', status_filter).limit(batch_size).execute()

        results = []

        for lead_data in leads_result.data:
            try:
                result = await self.process_lead(lead_data['id'], client_id)
                results.append(result)
            except Exception as e:
                results.append({
                    'lead_id': lead_data['id'],
                    'error': str(e)
                })

        return results

    async def get_leads(
        self,
        client_id: int,
        skip: int = 0,
        limit: int = 100,
        status: Optional[str] = None
    ) -> List[Lead]:
        """Get leads with pagination and filtering"""
        query = self.db.table('leads').select('*').eq('client_id', client_id)

        if status:
            query = query.eq('status', status)

        result = query.range(skip, skip + limit - 1).execute()

        return [Lead(**lead) for lead in result.data]

    async def get_lead(self, lead_id: int, client_id: int) -> Lead:
        """Get single lead by ID"""
        result = self.db.table('leads').select('*').eq('id', lead_id).eq('client_id', client_id).execute()

        if not result.data:
            raise ValueError(f"Lead {lead_id} not found")

        return Lead(**result.data[0])

    async def update_lead_email(
        self,
        lead_id: int,
        client_id: int,
        new_email: str
    ) -> Lead:
        """Update lead email address"""
        result = self.db.table('leads').update({'email': new_email}).eq('id', lead_id).eq('client_id', client_id).execute()

        if not result.data:
            raise ValueError(f"Lead {lead_id} not found")

        return Lead(**result.data[0])

    async def delete_lead(self, lead_id: int, client_id: int) -> bool:
        """Delete lead"""
        result = self.db.table('leads').delete().eq('id', lead_id).eq('client_id', client_id).execute()

        return len(result.data) > 0
```

### 2. `app/api/v1/leads.py`

```python
"""
Lead Management API Endpoints
"""

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Query
from typing import List, Optional
from supabase import Client
from langchain_openai import ChatOpenAI

from app.dependencies import get_supabase_client, get_llm_client
from app.services.lead_service import LeadService
from app.models.lead import (
    Lead,
    LeadCreate,
    LeadUpdate,
    LeadImportSummary,
    LeadProcessRequest
)

router = APIRouter(prefix="/leads", tags=["leads"])


def get_lead_service(
    db: Client = Depends(get_supabase_client),
    llm: ChatOpenAI = Depends(get_llm_client)
) -> LeadService:
    """Dependency to get lead service instance"""
    return LeadService(db, llm)


@router.post("/upload-csv", response_model=LeadImportSummary)
async def upload_csv(
    client_id: int,
    file: UploadFile = File(...),
    service: LeadService = Depends(get_lead_service)
):
    """
    Upload and import leads from CSV file

    Expected CSV columns:
    - Company Name (required)
    - Website (required)
    - Email
    - Contact Name
    - Title
    - Phone
    - LinkedIn
    - Industry
    - # Employees
    - Revenue
    - Location
    """
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")

    content = await file.read()
    csv_content = content.decode('utf-8')

    result = await service.import_csv(csv_content, client_id)

    return result


@router.post("/process", response_model=dict)
async def process_leads(
    request: LeadProcessRequest,
    service: LeadService = Depends(get_lead_service)
):
    """
    Process leads: scrape websites and generate emails

    Modes:
    - single: Process one lead by lead_id
    - batch: Process multiple pending leads (batch_size)
    """
    if request.mode == 'single':
        if not request.lead_id:
            raise HTTPException(status_code=400, detail="lead_id required for single mode")

        result = await service.process_lead(
            request.lead_id,
            request.client_id,
            request.generate_email
        )
        return result

    elif request.mode == 'batch':
        batch_size = request.batch_size or 10

        results = await service.process_batch(
            request.client_id,
            batch_size,
            request.status_filter or 'pending'
        )

        return {
            'mode': 'batch',
            'processed_count': len(results),
            'results': results
        }

    else:
        raise HTTPException(status_code=400, detail="Invalid mode. Use 'single' or 'batch'")


@router.get("", response_model=List[Lead])
async def list_leads(
    client_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    status: Optional[str] = Query(None),
    service: LeadService = Depends(get_lead_service)
):
    """
    List leads with pagination and filtering

    Query parameters:
    - client_id: Filter by client ID (required)
    - skip: Number of records to skip (pagination)
    - limit: Maximum number of records to return
    - status: Filter by status (pending, processed, etc.)
    """
    leads = await service.get_leads(client_id, skip, limit, status)
    return leads


@router.get("/{lead_id}", response_model=Lead)
async def get_lead(
    lead_id: int,
    client_id: int,
    service: LeadService = Depends(get_lead_service)
):
    """Get single lead details by ID"""
    try:
        lead = await service.get_lead(lead_id, client_id)
        return lead
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.put("/{lead_id}/email", response_model=Lead)
async def update_lead_email(
    lead_id: int,
    client_id: int,
    new_email: str,
    service: LeadService = Depends(get_lead_service)
):
    """Update lead email address"""
    try:
        lead = await service.update_lead_email(lead_id, client_id, new_email)
        return lead
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/{lead_id}")
async def delete_lead(
    lead_id: int,
    client_id: int,
    service: LeadService = Depends(get_lead_service)
):
    """Delete a lead"""
    success = await service.delete_lead(lead_id, client_id)

    if not success:
        raise HTTPException(status_code=404, detail=f"Lead {lead_id} not found")

    return {"message": f"Lead {lead_id} deleted successfully"}
```

### 3. Update `app/main.py`

Add the leads router:

```python
# Add this import at the top
from app.api.v1 import health, leads

# Add this line after health router
app.include_router(leads.router, prefix="/api/v1")
```

### 4. Update `app/api/v1/__init__.py`

```python
from . import health, leads

__all__ = ['health', 'leads']
```

## Testing Phase 2

### 1. Test CSV Upload

```bash
# Create a test CSV file first
# test_leads.csv:
# Company Name,Website,Email,Contact Name,Title
# Acme Corp,https://acme.com,john@acme.com,John Doe,CEO
# TechStart,https://techstart.io,jane@techstart.io,Jane Smith,CTO

curl -X POST "http://localhost:8000/api/v1/leads/upload-csv?client_id=1" \
  -F "file=@test_leads.csv"
```

### 2. Test Lead Processing

```bash
# Process single lead
curl -X POST "http://localhost:8000/api/v1/leads/process" \
  -H "Content-Type: application/json" \
  -d '{
    "client_id": 1,
    "mode": "single",
    "lead_id": 1,
    "generate_email": true
  }'

# Process batch
curl -X POST "http://localhost:8000/api/v1/leads/process" \
  -H "Content-Type: application/json" \
  -d '{
    "client_id": 1,
    "mode": "batch",
    "batch_size": 5,
    "generate_email": true
  }'
```

### 3. Test CRUD Operations

```bash
# List leads
curl "http://localhost:8000/api/v1/leads?client_id=1&limit=10"

# Get single lead
curl "http://localhost:8000/api/v1/leads/1?client_id=1"

# Update email
curl -X PUT "http://localhost:8000/api/v1/leads/1/email?client_id=1&new_email=newemail@example.com"

# Delete lead
curl -X DELETE "http://localhost:8000/api/v1/leads/1?client_id=1"
```

## Validation Checklist

- [ ] CSV upload accepts valid files and rejects invalid ones
- [ ] Duplicate detection works correctly
- [ ] Website scraping extracts meaningful data
- [ ] AI email generation produces personalized content
- [ ] Batch processing handles errors gracefully
- [ ] Pagination works correctly
- [ ] All CRUD operations validate client_id
- [ ] Error messages are clear and helpful

## Next Steps

After Phase 2 completion, proceed to `PHASE_3_EMAIL_GENERATION.md`
