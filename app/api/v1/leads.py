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
