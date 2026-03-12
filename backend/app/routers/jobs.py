"""Jobs API Router — includes manual CRUD and scraper trigger"""
from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models import Job, Company, JobStatus
from app.schemas import JobCreate, JobResponse, JobUpdate
from app.scrapers import scrape_greenhouse_jobs
from app.services.matcher import run_matching

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.get("/", response_model=list[JobResponse])
async def list_jobs(
    status: Optional[str] = None,
    has_warm_contact: Optional[bool] = None,
    company_id: Optional[str] = None,
    search: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    query = select(Job)
    if status:
        query = query.where(Job.status == status)
    if has_warm_contact is not None:
        query = query.where(Job.has_warm_contact == has_warm_contact)
    if company_id:
        query = query.where(Job.company_id == company_id)
    if search:
        query = query.where(Job.title.ilike(f"%{search}%"))
    query = query.order_by(Job.posted_at.desc().nullslast()).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/", response_model=JobResponse, status_code=201)
async def create_job(payload: JobCreate, db: AsyncSession = Depends(get_db)):
    job = Job(**payload.model_dump(exclude_unset=True))
    job.posted_at = datetime.now(timezone.utc)
    db.add(job)
    await db.commit()
    await db.refresh(job)
    return job


@router.patch("/{job_id}", response_model=JobResponse)
async def update_job(job_id: str, payload: JobUpdate, db: AsyncSession = Depends(get_db)):
    job = await db.get(Job, job_id)
    if not job:
        raise HTTPException(404, "Job not found")

    update_data = payload.model_dump(exclude_unset=True)

    if "status" in update_data and update_data["status"] == JobStatus.APPLIED:
        job.applied_at = datetime.now(timezone.utc)

    for key, value in update_data.items():
        setattr(job, key, value)

    await db.commit()
    await db.refresh(job)
    return job


# ─── SCRAPER ENDPOINTS ───────────────────────────────────────────────────────

@router.post("/scrape/greenhouse", tags=["Scraping"])
async def trigger_greenhouse_scrape(db: AsyncSession = Depends(get_db)):
    """Scrape jobs from all companies with Greenhouse board tokens."""
    result = await db.execute(
        select(Company).where(Company.greenhouse_board_token.isnot(None))
    )
    companies = result.scalars().all()

    total_new = 0
    for company in companies:
        jobs_data = await scrape_greenhouse_jobs(company.greenhouse_board_token, company)

        for job_data in jobs_data:
            # Check if we already have this job
            existing = await db.execute(
                select(Job).where(
                    Job.external_id == job_data["external_id"],
                    Job.source == "greenhouse",
                )
            )
            if existing.scalar_one_or_none():
                continue

            job = Job(**job_data)
            db.add(job)
            total_new += 1

    await db.commit()

    # Run matching after scraping
    matches = await run_matching(db)

    return {
        "scraped_companies": len(companies),
        "new_jobs": total_new,
        "warm_matches_found": len(matches),
    }


@router.post("/match", tags=["Matching"])
async def trigger_matching(db: AsyncSession = Depends(get_db)):
    """Manually trigger the contact ↔ job matching engine."""
    matches = await run_matching(db)
    return {
        "matches_found": len(matches),
        "details": [
            {
                "job_title": m["job"].title,
                "company": m["company"].name if m["company"] else "Unknown",
                "contacts": [c.full_name for c in m["contacts"]],
            }
            for m in matches
        ],
    }
