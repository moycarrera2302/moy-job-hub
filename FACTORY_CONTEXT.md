# Factory Droid Context — MoyJobHub

## Who Is This For
Moy (Moises Carrera) — mechatronics engineer finishing his Master's at Notre Dame's ESTEEM program (graduating May 2026). He's actively job searching for APM, NPI Engineering, and Product Dev roles. He recently visited Silicon Valley (Zendesk, Airbnb, Astranis) and attended speaker panels with executives from Zema Global, HashiCorp, Endor Labs, Bloomreach, and Plug & Play.

## What This App Does
A personal networking CRM + job scraper that helps Moy:
1. Track every professional contact and when he last reached out
2. Find job postings matching his target roles
3. Cross-reference contacts with job postings ("you know someone here")
4. Generate tailored outreach emails using his profile

## Architecture Decisions
- **SQLite** (not PostgreSQL) — this is a single-user app, zero setup needed
- **aiosqlite** for async SQLite access with SQLAlchemy
- **httpx** for async HTTP (scraping job boards)
- **BeautifulSoup4** for HTML parsing
- All API endpoints return JSON, prefixed `/api/v1/`
- Frontend is React + TypeScript + TailwindCSS + Zustand

## Key Patterns
- UUIDs for all primary keys
- Timestamps on everything (created_at, updated_at)
- Contact ↔ Company is many-to-one (a person works at one company)
- Interaction logs tie to a contact (call, email, LinkedIn message, in-person)
- Jobs tie to a company and have a `matched_contacts` computed field
- The matcher service runs on-demand: given all contacts and all jobs, find overlaps by company name fuzzy matching

## Conventions
- English for code, but UI labels can be bilingual (Moy switches between English and Spanish)
- Date format: ISO 8601 everywhere
- Follow-up logic: a contact is "stale" if last interaction > 7 days and there's no future follow-up date set

## What Droids Should Build Next
Priority order:
1. **React Dashboard** — the main page showing:
   - Stat cards: total contacts, stale contacts, new jobs this week, warm intros available
   - "Action needed" list: contacts to follow up with today
   - "Hot matches" list: jobs at companies where Moy has a contact
   - Recent jobs feed sorted by posted date
2. **Contact detail page** — full profile, interaction timeline, connected jobs
3. **Job scraper implementation** — start with Greenhouse (they have public JSON APIs for job boards), then add LinkedIn via RSS or API
4. **Outreach message generator** — given a contact + a job posting + Moy's profile, draft a personalized email
5. **CSV import** — so Moy can bulk-upload contacts from spreadsheets
