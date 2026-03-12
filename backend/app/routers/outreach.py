"""Outreach API Router — generates personalized messages"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models import Contact, Job, Profile, Company
from app.schemas import OutreachRequest, OutreachDraft
from app.services.outreach import generate_outreach

router = APIRouter(prefix="/outreach", tags=["Outreach"])


@router.post("/draft", response_model=OutreachDraft)
async def draft_outreach(
    payload: OutreachRequest,
    db: AsyncSession = Depends(get_db),
):
    # Get contact
    contact = await db.get(Contact, payload.contact_id)
    if not contact:
        raise HTTPException(404, "Contact not found")

    # Get profile (should be exactly 1)
    profile_result = await db.execute(select(Profile).limit(1))
    profile = profile_result.scalar_one_or_none()
    if not profile:
        raise HTTPException(400, "Profile not set up yet — add your profile first")

    # Get job if specified
    job = None
    if payload.job_id:
        job = await db.get(Job, payload.job_id)

    # Get company
    company = None
    if contact.company_id:
        company = await db.get(Company, contact.company_id)

    # Generate
    draft = generate_outreach(
        contact=contact,
        profile=profile,
        job=job,
        company=company,
        purpose=payload.purpose,
        channel=payload.channel,
        tone=payload.tone,
    )

    return OutreachDraft(**draft)
