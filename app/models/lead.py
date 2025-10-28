"""Lead Pydantic Models"""

from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, EmailStr


class LeadBase(BaseModel):
    """Base lead model with common fields"""
    name: Optional[str] = Field(None, description="Lead's full name")
    role: Optional[str] = Field(None, description="Job title/role")
    company_name: str = Field(..., description="Company name")
    company_website: str = Field(..., description="Company website URL")
    email: Optional[EmailStr] = Field(None, description="Lead's email address")

    # Enrichment fields (from Apollo)
    industry: Optional[str] = None
    employees: Optional[str] = None
    technologies: Optional[str] = None
    annual_revenue: Optional[str] = None
    linkedin_url: Optional[str] = None
    company_linkedin_url: Optional[str] = None
    seniority: Optional[str] = None
    departments: Optional[str] = None


class LeadCreate(LeadBase):
    """Model for creating a new lead"""
    client_id: int = Field(..., description="Client ID this lead belongs to")
    status: str = Field(default="new", description="Lead status")


class LeadUpdate(BaseModel):
    """Model for updating an existing lead"""
    name: Optional[str] = None
    role: Optional[str] = None
    email: Optional[EmailStr] = None
    status: Optional[str] = None


class Lead(LeadBase):
    """Complete lead model with database fields"""
    id: int
    client_id: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class LeadWithEmail(Lead):
    """Lead model with associated generated email"""
    generated_email: Optional[Dict[str, Any]] = None


class LeadImportSummary(BaseModel):
    """Summary of CSV import operation"""
    total_rows: int = Field(..., description="Total rows in CSV")
    valid_leads: int = Field(..., description="Number of valid leads")
    duplicates_skipped: int = Field(..., description="Duplicate leads skipped")
    errors: int = Field(..., description="Number of errors")
    imported_leads: int = Field(..., description="Successfully imported leads")
    error_details: Optional[list[str]] = Field(default=None, description="Error messages")


class LeadProcessRequest(BaseModel):
    """Request model for processing leads"""
    client_id: int = Field(..., description="Client ID")
    mode: str = Field(..., description="Processing mode: 'single' or 'batch'")
    lead_id: Optional[int] = Field(None, description="Specific lead ID for single mode")
    generate_email: bool = Field(default=True, description="Whether to generate email")
    batch_size: Optional[int] = Field(default=10, ge=1, le=50, description="Batch size for batch mode")
    status_filter: Optional[str] = Field(default='pending', description="Status filter for batch mode")
