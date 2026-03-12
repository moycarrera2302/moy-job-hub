"""
Smart Matching Engine — MoyJobHub
Cross-references contacts with job postings to find warm intro opportunities.
"""
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models import Contact, Company, Job, JobStatus


async def run_matching(db: AsyncSession) -> list[dict]:
    """
    For every open job, check if we have contacts at that company.
    Returns a list of matches: {job, contacts, company}.
    """
    # Get all non-closed jobs
    active_statuses = [JobStatus.NEW, JobStatus.INTERESTED]
    jobs_result = await db.execute(
        select(Job).where(Job.status.in_(active_statuses)).order_by(Job.posted_at.desc())
    )
    jobs = jobs_result.scalars().all()

    matches = []

    for job in jobs:
        if not job.company_id:
            continue

        # Find contacts at this company
        contacts_result = await db.execute(
            select(Contact).where(Contact.company_id == job.company_id)
        )
        contacts = contacts_result.scalars().all()

        if contacts:
            # Update job with match info
            job.has_warm_contact = True
            job.matched_contact_ids = [c.id for c in contacts]

            # Get company info
            company = await db.get(Company, job.company_id)

            matches.append({
                "job": job,
                "contacts": contacts,
                "company": company,
            })
        else:
            job.has_warm_contact = False
            job.matched_contact_ids = []

    await db.commit()
    return matches


async def find_stale_contacts(db: AsyncSession, days: int = 7) -> list[Contact]:
    """
    Find contacts where:
    - Last interaction was more than N days ago
    - AND no future follow-up is scheduled
    """
    from datetime import timedelta
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)

    result = await db.execute(
        select(Contact).where(
            (Contact.last_interaction_at < cutoff) | (Contact.last_interaction_at.is_(None)),
            (Contact.next_follow_up.is_(None)) | (Contact.next_follow_up < datetime.now(timezone.utc)),
        ).order_by(Contact.last_interaction_at.asc())
    )
    return result.scalars().all()


async def get_todays_follow_ups(db: AsyncSession) -> list[Contact]:
    """Get contacts with follow-ups due today or overdue."""
    now = datetime.now(timezone.utc)
    end_of_day = now.replace(hour=23, minute=59, second=59)

    result = await db.execute(
        select(Contact).where(
            Contact.next_follow_up <= end_of_day,
            Contact.next_follow_up.isnot(None),
        ).order_by(Contact.next_follow_up.asc())
    )
    return result.scalars().all()


async def compute_relevance_score(job: Job, target_roles: list[str]) -> float:
    """
    Simple keyword-based relevance scoring.
    Returns 0.0 to 1.0 based on how well the job title matches target roles.
    """
    title_lower = job.title.lower()
    max_score = 0.0

    for role in target_roles:
        role_words = role.lower().split()
        matches = sum(1 for word in role_words if word in title_lower)
        score = matches / len(role_words) if role_words else 0
        max_score = max(max_score, score)

    # Bonus for warm contact
    if job.has_warm_contact:
        max_score = min(1.0, max_score + 0.2)

    return round(max_score, 2)
