"""
Contacts API Router — MoyJobHub
"""
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.database import get_db
from app.models import Contact, Interaction, Company
from app.schemas import (
    ContactCreate, ContactResponse, ContactUpdate,
    InteractionCreate, InteractionResponse,
)

router = APIRouter(prefix="/contacts", tags=["Contacts"])


@router.get("/", response_model=list[ContactResponse])
async def list_contacts(
    search: Optional[str] = None,
    warmth: Optional[str] = None,
    source: Optional[str] = None,
    company_id: Optional[str] = None,
    stale: Optional[bool] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    query = select(Contact)

    if search:
        query = query.where(
            Contact.first_name.ilike(f"%{search}%") |
            Contact.last_name.ilike(f"%{search}%") |
            Contact.title.ilike(f"%{search}%")
        )
    if warmth:
        query = query.where(Contact.warmth == warmth)
    if source:
        query = query.where(Contact.source == source)
    if company_id:
        query = query.where(Contact.company_id == company_id)
    if stale:
        from datetime import timedelta
        cutoff = datetime.now(timezone.utc) - timedelta(days=7)
        query = query.where(
            (Contact.last_interaction_at < cutoff) | (Contact.last_interaction_at.is_(None))
        )

    query = query.order_by(Contact.updated_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/", response_model=ContactResponse, status_code=201)
async def create_contact(
    payload: ContactCreate,
    db: AsyncSession = Depends(get_db),
):
    contact = Contact(**payload.model_dump(exclude_unset=True))
    db.add(contact)
    await db.commit()
    await db.refresh(contact)
    return contact


@router.get("/{contact_id}", response_model=ContactResponse)
async def get_contact(contact_id: str, db: AsyncSession = Depends(get_db)):
    contact = await db.get(Contact, contact_id)
    if not contact:
        raise HTTPException(404, "Contact not found")
    return contact


@router.patch("/{contact_id}", response_model=ContactResponse)
async def update_contact(
    contact_id: str,
    payload: ContactUpdate,
    db: AsyncSession = Depends(get_db),
):
    contact = await db.get(Contact, contact_id)
    if not contact:
        raise HTTPException(404, "Contact not found")

    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(contact, key, value)

    await db.commit()
    await db.refresh(contact)
    return contact


@router.delete("/{contact_id}", status_code=204)
async def delete_contact(contact_id: str, db: AsyncSession = Depends(get_db)):
    contact = await db.get(Contact, contact_id)
    if not contact:
        raise HTTPException(404, "Contact not found")
    await db.delete(contact)
    await db.commit()


# ─── INTERACTIONS ─────────────────────────────────────────────────────────────

@router.get("/{contact_id}/interactions", response_model=list[InteractionResponse])
async def list_interactions(contact_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Interaction)
        .where(Interaction.contact_id == contact_id)
        .order_by(Interaction.date.desc())
    )
    return result.scalars().all()


@router.post("/{contact_id}/interactions", response_model=InteractionResponse, status_code=201)
async def log_interaction(
    contact_id: str,
    payload: InteractionCreate,
    db: AsyncSession = Depends(get_db),
):
    contact = await db.get(Contact, contact_id)
    if not contact:
        raise HTTPException(404, "Contact not found")

    interaction = Interaction(**payload.model_dump())
    db.add(interaction)

    # Update contact's last interaction timestamp
    contact.last_interaction_at = payload.date

    # Auto-update warmth based on recency
    contact.warmth = "warm"

    await db.commit()
    await db.refresh(interaction)
    return interaction
