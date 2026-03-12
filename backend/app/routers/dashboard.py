"""Dashboard API Router — stats, follow-ups, warm matches"""
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.models import Contact, Job, JobStatus, Company
from app.services.matcher import find_stale_contacts, get_todays_follow_ups, run_matching
from app.config import get_settings

settings = get_settings()
router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats")
async def get_dashboard_stats(db: AsyncSession = Depends(get_db)):
    now = datetime.now(timezone.utc)
    week_ago = now - timedelta(days=7)

    # Total contacts
    total_contacts = (await db.execute(select(func.count(Contact.id)))).scalar() or 0

    # Stale contacts
    stale = await find_stale_contacts(db, days=settings.STALE_CONTACT_DAYS)

    # Today's follow-ups
    todays = await get_todays_follow_ups(db)

    # Job stats
    total_jobs = (await db.execute(select(func.count(Job.id)))).scalar() or 0

    new_this_week = (await db.execute(
        select(func.count(Job.id)).where(Job.created_at >= week_ago)
    )).scalar() or 0

    warm_jobs = (await db.execute(
        select(func.count(Job.id)).where(Job.has_warm_contact == True)
    )).scalar() or 0

    in_progress = (await db.execute(
        select(func.count(Job.id)).where(Job.status.in_([
            JobStatus.INTERESTED, JobStatus.APPLIED,
            JobStatus.PHONE_SCREEN, JobStatus.INTERVIEW,
        ]))
    )).scalar() or 0

    return {
        "total_contacts": total_contacts,
        "stale_contacts": len(stale),
        "contacts_to_follow_up_today": len(todays),
        "total_jobs": total_jobs,
        "new_jobs_this_week": new_this_week,
        "jobs_with_warm_contact": warm_jobs,
        "applications_in_progress": in_progress,
    }


@router.get("/follow-ups")
async def get_follow_ups(db: AsyncSession = Depends(get_db)):
    """Get contacts that need follow-up today + stale contacts."""
    todays = await get_todays_follow_ups(db)
    stale = await find_stale_contacts(db, days=settings.STALE_CONTACT_DAYS)

    results = []
    for contact in todays + stale:
        company = None
        if contact.company_id:
            company = await db.get(Company, contact.company_id)

        days_since = None
        if contact.last_interaction_at:
            days_since = (datetime.now(timezone.utc) - contact.last_interaction_at).days

        results.append({
            "contact_id": contact.id,
            "name": contact.full_name,
            "title": contact.title,
            "company": company.name if company else None,
            "warmth": contact.warmth,
            "days_since_last_interaction": days_since,
            "next_follow_up": contact.next_follow_up.isoformat() if contact.next_follow_up else None,
            "follow_up_notes": contact.follow_up_notes,
        })

    return results


@router.get("/warm-matches")
async def get_warm_matches(db: AsyncSession = Depends(get_db)):
    """Get jobs where we have a warm contact at the company."""
    matches = await run_matching(db)
    return [
        {
            "job_id": m["job"].id,
            "job_title": m["job"].title,
            "job_url": m["job"].url,
            "job_location": m["job"].location,
            "company_name": m["company"].name if m["company"] else "Unknown",
            "contacts": [
                {
                    "id": c.id,
                    "name": c.full_name,
                    "title": c.title,
                    "warmth": c.warmth,
                    "last_interaction": c.last_interaction_at.isoformat() if c.last_interaction_at else None,
                }
                for c in m["contacts"]
            ],
        }
        for m in matches
    ]
