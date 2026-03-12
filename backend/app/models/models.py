"""
MoyJobHub Database Models
Personal networking CRM with job tracking and smart matching.
"""
import uuid
from datetime import datetime, timezone
from enum import Enum as PyEnum

from sqlalchemy import (
    Column, String, Text, Integer, Float, Boolean, DateTime,
    ForeignKey, Enum, JSON, Index
)
from sqlalchemy.orm import DeclarativeBase, relationship, Mapped, mapped_column
from sqlalchemy.sql import func


class Base(DeclarativeBase):
    pass


# ─── ENUMS ────────────────────────────────────────────────────────────────────

class ContactSource(str, PyEnum):
    CONFERENCE = "conference"
    COMPANY_VISIT = "company_visit"
    ESTEEM = "esteem"
    LINKEDIN = "linkedin"
    REFERRAL = "referral"
    COLD_OUTREACH = "cold_outreach"
    CLASS = "class"
    OTHER = "other"


class InteractionType(str, PyEnum):
    EMAIL = "email"
    LINKEDIN_MESSAGE = "linkedin_message"
    PHONE_CALL = "phone_call"
    IN_PERSON = "in_person"
    VIDEO_CALL = "video_call"
    COFFEE_CHAT = "coffee_chat"
    EVENT = "event"
    OTHER = "other"


class ContactWarmth(str, PyEnum):
    HOT = "hot"          # Active conversation, recent meeting
    WARM = "warm"        # Met recently, good rapport
    COOL = "cool"        # Met once, need to follow up
    COLD = "cold"        # No interaction in a while
    NEW = "new"          # Just added, haven't reached out


class JobStatus(str, PyEnum):
    NEW = "new"                  # Just scraped/found
    INTERESTED = "interested"    # Want to apply
    APPLIED = "applied"
    PHONE_SCREEN = "phone_screen"
    INTERVIEW = "interview"
    OFFER = "offer"
    REJECTED = "rejected"
    PASSED = "passed"            # I decided not to pursue


class RelationshipStrength(str, PyEnum):
    STRONG = "strong"      # Multiple interactions, mutual value
    MODERATE = "moderate"  # A couple of good conversations
    LIGHT = "light"        # Met once, exchanged info
    ASPIRATIONAL = "aspirational"  # Want to connect, haven't yet


# ─── MIXIN ────────────────────────────────────────────────────────────────────

class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(),
        onupdate=func.now(), nullable=False
    )


# ─── COMPANY ──────────────────────────────────────────────────────────────────

class Company(Base, TimestampMixin):
    __tablename__ = "companies"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    domain: Mapped[str | None] = mapped_column(String(255))  # e.g., "zendesk.com"
    industry: Mapped[str | None] = mapped_column(String(100))
    size: Mapped[str | None] = mapped_column(String(50))  # "startup", "mid", "enterprise"
    location: Mapped[str | None] = mapped_column(String(255))
    website: Mapped[str | None] = mapped_column(String(500))
    linkedin_url: Mapped[str | None] = mapped_column(String(500))
    careers_url: Mapped[str | None] = mapped_column(String(500))  # Their careers/jobs page
    greenhouse_board_token: Mapped[str | None] = mapped_column(String(100))  # For API scraping
    lever_board_slug: Mapped[str | None] = mapped_column(String(100))
    notes: Mapped[str | None] = mapped_column(Text)
    is_target: Mapped[bool] = mapped_column(Boolean, default=False)  # Companies I'm actively targeting

    # Relationships
    contacts = relationship("Contact", back_populates="company")
    jobs = relationship("Job", back_populates="company")


# ─── CONTACT ──────────────────────────────────────────────────────────────────

class Contact(Base, TimestampMixin):
    __tablename__ = "contacts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str | None] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(20))
    linkedin_url: Mapped[str | None] = mapped_column(String(500))
    title: Mapped[str | None] = mapped_column(String(255))  # "VP Product Management"
    department: Mapped[str | None] = mapped_column(String(100))

    # Networking metadata
    source: Mapped[ContactSource] = mapped_column(Enum(ContactSource), default=ContactSource.OTHER)
    source_detail: Mapped[str | None] = mapped_column(String(255))  # "Silicon Valley Spring Break trip"
    warmth: Mapped[ContactWarmth] = mapped_column(Enum(ContactWarmth), default=ContactWarmth.NEW)
    relationship_strength: Mapped[RelationshipStrength] = mapped_column(
        Enum(RelationshipStrength), default=RelationshipStrength.LIGHT
    )

    # Follow-up tracking
    last_interaction_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    next_follow_up: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    follow_up_notes: Mapped[str | None] = mapped_column(Text)

    # Context
    how_we_met: Mapped[str | None] = mapped_column(Text)  # Free text: "Met at Zendesk office visit"
    what_we_discussed: Mapped[str | None] = mapped_column(Text)
    can_help_with: Mapped[str | None] = mapped_column(Text)  # "Internal referral at Zendesk"
    i_can_help_with: Mapped[str | None] = mapped_column(Text)  # Value I bring to them
    tags: Mapped[dict | None] = mapped_column(JSON)  # ["mentor", "hiring_manager", "esteem"]
    notes: Mapped[str | None] = mapped_column(Text)

    # Relationships
    company_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("companies.id"))
    company = relationship("Company", back_populates="contacts")
    interactions = relationship("Interaction", back_populates="contact", order_by="Interaction.date.desc()")

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    __table_args__ = (
        Index("idx_contact_warmth", "warmth"),
        Index("idx_contact_follow_up", "next_follow_up"),
    )


# ─── INTERACTION LOG ──────────────────────────────────────────────────────────

class Interaction(Base, TimestampMixin):
    __tablename__ = "interactions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    interaction_type: Mapped[InteractionType] = mapped_column(Enum(InteractionType), nullable=False)
    date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    subject: Mapped[str | None] = mapped_column(String(500))
    notes: Mapped[str | None] = mapped_column(Text)  # What happened, what was discussed
    outcome: Mapped[str | None] = mapped_column(Text)  # "They said to apply and mention their name"
    direction: Mapped[str] = mapped_column(String(10), default="outbound")  # inbound / outbound

    # Relationships
    contact_id: Mapped[str] = mapped_column(String(36), ForeignKey("contacts.id"), nullable=False)
    contact = relationship("Contact", back_populates="interactions")


# ─── JOB POSTING ──────────────────────────────────────────────────────────────

class Job(Base, TimestampMixin):
    __tablename__ = "jobs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    url: Mapped[str | None] = mapped_column(String(1000))
    location: Mapped[str | None] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text)
    salary_range: Mapped[str | None] = mapped_column(String(100))
    posted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    source: Mapped[str] = mapped_column(String(50), default="manual")  # "greenhouse", "linkedin", "lever", "manual"
    external_id: Mapped[str | None] = mapped_column(String(255))  # ID from the job board

    # Application tracking
    status: Mapped[JobStatus] = mapped_column(Enum(JobStatus), default=JobStatus.NEW)
    applied_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    application_notes: Mapped[str | None] = mapped_column(Text)

    # Matching
    relevance_score: Mapped[float | None] = mapped_column(Float)  # 0-1, how well it matches profile
    has_warm_contact: Mapped[bool] = mapped_column(Boolean, default=False)
    matched_contact_ids: Mapped[dict | None] = mapped_column(JSON)  # List of contact IDs at this company

    # Tags
    tags: Mapped[dict | None] = mapped_column(JSON)  # ["apm", "hardware", "remote"]
    notes: Mapped[str | None] = mapped_column(Text)

    # Relationships
    company_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("companies.id"))
    company = relationship("Company", back_populates="jobs")

    __table_args__ = (
        Index("idx_job_status", "status"),
        Index("idx_job_posted", "posted_at"),
        Index("idx_job_warm", "has_warm_contact"),
    )


# ─── MY PROFILE ──────────────────────────────────────────────────────────────
# Stores Moy's own info for generating outreach messages

class Profile(Base, TimestampMixin):
    __tablename__ = "profile"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    full_name: Mapped[str] = mapped_column(String(200), nullable=False)
    email: Mapped[str | None] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(20))
    linkedin_url: Mapped[str | None] = mapped_column(String(500))
    headline: Mapped[str | None] = mapped_column(String(500))  # "Mechatronics Engineer | ESTEEM @ Notre Dame"
    summary: Mapped[str | None] = mapped_column(Text)  # Elevator pitch
    education: Mapped[dict | None] = mapped_column(JSON)
    experience: Mapped[dict | None] = mapped_column(JSON)
    skills: Mapped[dict | None] = mapped_column(JSON)
    target_roles: Mapped[dict | None] = mapped_column(JSON)
    target_industries: Mapped[dict | None] = mapped_column(JSON)
    target_locations: Mapped[dict | None] = mapped_column(JSON)
    resume_text: Mapped[str | None] = mapped_column(Text)  # Plain text version of resume
    fun_facts: Mapped[dict | None] = mapped_column(JSON)  # For personalizing outreach
