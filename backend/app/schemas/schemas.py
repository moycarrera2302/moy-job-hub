"""
MoyJobHub API Schemas
"""
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from app.models import (
    ContactSource, ContactWarmth, RelationshipStrength,
    InteractionType, JobStatus,
)


# ─── COMPANY ──────────────────────────────────────────────────────────────────

class CompanyCreate(BaseModel):
    name: str = Field(max_length=255)
    domain: Optional[str] = None
    industry: Optional[str] = None
    size: Optional[str] = None
    location: Optional[str] = None
    website: Optional[str] = None
    linkedin_url: Optional[str] = None
    careers_url: Optional[str] = None
    greenhouse_board_token: Optional[str] = None
    lever_board_slug: Optional[str] = None
    notes: Optional[str] = None
    is_target: bool = False


class CompanyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    domain: Optional[str]
    industry: Optional[str]
    size: Optional[str]
    location: Optional[str]
    website: Optional[str]
    linkedin_url: Optional[str]
    careers_url: Optional[str]
    is_target: bool
    notes: Optional[str]
    created_at: datetime


class CompanyWithStats(CompanyResponse):
    contact_count: int = 0
    open_job_count: int = 0


# ─── CONTACT ──────────────────────────────────────────────────────────────────

class ContactCreate(BaseModel):
    first_name: str = Field(max_length=100)
    last_name: str = Field(max_length=100)
    email: Optional[str] = None
    phone: Optional[str] = None
    linkedin_url: Optional[str] = None
    title: Optional[str] = None
    department: Optional[str] = None
    company_id: Optional[str] = None
    source: ContactSource = ContactSource.OTHER
    source_detail: Optional[str] = None
    warmth: ContactWarmth = ContactWarmth.NEW
    relationship_strength: RelationshipStrength = RelationshipStrength.LIGHT
    how_we_met: Optional[str] = None
    what_we_discussed: Optional[str] = None
    can_help_with: Optional[str] = None
    i_can_help_with: Optional[str] = None
    tags: Optional[list[str]] = None
    notes: Optional[str] = None
    next_follow_up: Optional[datetime] = None
    follow_up_notes: Optional[str] = None


class ContactResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    first_name: str
    last_name: str
    email: Optional[str]
    phone: Optional[str]
    linkedin_url: Optional[str]
    title: Optional[str]
    department: Optional[str]
    company_id: Optional[str]
    source: ContactSource
    source_detail: Optional[str]
    warmth: ContactWarmth
    relationship_strength: RelationshipStrength
    how_we_met: Optional[str]
    what_we_discussed: Optional[str]
    can_help_with: Optional[str]
    i_can_help_with: Optional[str]
    tags: Optional[list]
    notes: Optional[str]
    last_interaction_at: Optional[datetime]
    next_follow_up: Optional[datetime]
    follow_up_notes: Optional[str]
    created_at: datetime


class ContactUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    linkedin_url: Optional[str] = None
    title: Optional[str] = None
    company_id: Optional[str] = None
    warmth: Optional[ContactWarmth] = None
    relationship_strength: Optional[RelationshipStrength] = None
    can_help_with: Optional[str] = None
    next_follow_up: Optional[datetime] = None
    follow_up_notes: Optional[str] = None
    notes: Optional[str] = None
    tags: Optional[list[str]] = None


# ─── INTERACTION ──────────────────────────────────────────────────────────────

class InteractionCreate(BaseModel):
    contact_id: str
    interaction_type: InteractionType
    date: datetime
    subject: Optional[str] = None
    notes: Optional[str] = None
    outcome: Optional[str] = None
    direction: str = "outbound"


class InteractionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    contact_id: str
    interaction_type: InteractionType
    date: datetime
    subject: Optional[str]
    notes: Optional[str]
    outcome: Optional[str]
    direction: str
    created_at: datetime


# ─── JOB ──────────────────────────────────────────────────────────────────────

class JobCreate(BaseModel):
    title: str = Field(max_length=500)
    url: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    salary_range: Optional[str] = None
    company_id: Optional[str] = None
    source: str = "manual"
    external_id: Optional[str] = None
    tags: Optional[list[str]] = None
    notes: Optional[str] = None


class JobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    title: str
    url: Optional[str]
    location: Optional[str]
    description: Optional[str]
    salary_range: Optional[str]
    posted_at: Optional[datetime]
    source: str
    status: JobStatus
    applied_at: Optional[datetime]
    relevance_score: Optional[float]
    has_warm_contact: bool
    matched_contact_ids: Optional[list]
    company_id: Optional[str]
    tags: Optional[list]
    notes: Optional[str]
    created_at: datetime


class JobUpdate(BaseModel):
    status: Optional[JobStatus] = None
    notes: Optional[str] = None
    application_notes: Optional[str] = None
    tags: Optional[list[str]] = None


# ─── DASHBOARD ────────────────────────────────────────────────────────────────

class DashboardStats(BaseModel):
    total_contacts: int
    stale_contacts: int  # No interaction in 7+ days, no follow-up set
    contacts_to_follow_up_today: int
    total_jobs: int
    new_jobs_this_week: int
    jobs_with_warm_contact: int
    applications_in_progress: int
    warm_intros_available: int  # Jobs where I know someone at the company


class WarmMatch(BaseModel):
    job: JobResponse
    contacts: list[ContactResponse]
    company: CompanyResponse


class FollowUpReminder(BaseModel):
    contact: ContactResponse
    company_name: Optional[str]
    days_since_last_interaction: int
    follow_up_notes: Optional[str]


# ─── OUTREACH ─────────────────────────────────────────────────────────────────

class OutreachRequest(BaseModel):
    contact_id: str
    job_id: Optional[str] = None  # If outreach is about a specific job
    purpose: str = "follow_up"  # "follow_up", "warm_intro", "cold_outreach", "thank_you"
    channel: str = "email"  # "email", "linkedin"
    tone: str = "professional_friendly"  # "professional_friendly", "casual", "formal"


class OutreachDraft(BaseModel):
    subject: Optional[str]  # For emails
    body: str
    channel: str
    contact_name: str
    purpose: str
