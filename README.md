# MoyJobHub — Personal Networking & Job Search Command Center

> A personal CRM + job scraper + outreach engine for Moy's job search.
> Built to track contacts, find matching roles, and generate tailored outreach.

---

## What This Does

1. **Contact CRM** — Store every person you meet: name, company, role, how you met, last interaction, follow-up reminders
2. **Job Scraper** — Pulls job postings from LinkedIn, Greenhouse, and Lever boards matching your target roles (APM, NPI Engineering, Product Dev, Business Analyst)
3. **Smart Matching** — Cross-references your contacts with job postings: "You know someone at this company that just posted a role"
4. **Outreach Drafts** — Uses your profile data to generate personalized follow-up emails and LinkedIn messages
5. **Dashboard** — See everything at a glance: stale contacts, new matching jobs, warm intro opportunities

---

## Architecture

```
moy-job-hub/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point
│   │   ├── config.py            # Settings
│   │   ├── database.py          # SQLite async setup
│   │   ├── models/              # SQLAlchemy models
│   │   │   └── models.py        # Contact, Company, Job, Interaction, Profile
│   │   ├── schemas/             # Pydantic schemas
│   │   │   └── schemas.py
│   │   ├── routers/             # API endpoints
│   │   │   ├── contacts.py
│   │   │   ├── companies.py
│   │   │   ├── jobs.py
│   │   │   ├── dashboard.py
│   │   │   └── outreach.py
│   │   ├── scrapers/            # Job board scrapers
│   │   │   ├── base.py          # Abstract scraper
│   │   │   ├── linkedin.py
│   │   │   └── greenhouse.py
│   │   ├── services/
│   │   │   ├── matcher.py       # Contact ↔ Job matching
│   │   │   └── outreach.py      # Message generation
│   │   └── seed.py              # Moy's real seed data
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                    # React + TypeScript + TailwindCSS
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── stores/
│   │   └── types/
│   ├── package.json
│   └── Dockerfile
├── data/                        # SQLite DB lives here
├── docker-compose.yml
├── FACTORY_CONTEXT.md           # Instructions for Factory Droids
└── README.md
```

## Tech Stack

| Layer     | Tech                              | Why                                      |
|-----------|-----------------------------------|------------------------------------------|
| Backend   | FastAPI + Python 3.11             | Fast to build, great for scraping        |
| Database  | SQLite (aiosqlite)                | Zero setup, portable, perfect for 1 user |
| Scraping  | httpx + BeautifulSoup4            | Async HTTP + HTML parsing                |
| Frontend  | React 18 + TypeScript + Tailwind  | Modern, fast UI                          |
| State     | Zustand                           | Lightweight state management             |
| Container | Docker Compose                    | One command to run everything             |

## Quick Start

```bash
# Clone and run
git clone <repo-url>
cd moy-job-hub

# Option A: Docker (recommended)
docker-compose up -d
# Frontend: http://localhost:3000
# API Docs: http://localhost:8000/docs

# Option B: Local development
cd backend && pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

cd frontend && npm install && npm run dev
```

## Seed Data

Run `python -m app.seed` to populate with Moy's real contact network:
- Silicon Valley trip contacts (Zendesk, Airbnb, Astranis)
- Speaker panel contacts (Steve Broad/Zema, HashiCorp, Endor Labs, Bloomreach)
- ESTEEM program classmates and professors
- Target job searches pre-configured

## Target Roles

The scraper searches for these positions:
- Associate Product Manager (APM)
- NPI Engineer / New Product Introduction
- Product Development Engineer
- Business Analyst / Strategy Analyst
- Technical Program Manager

## Development Roadmap

### Phase 1 — Core (This Codebase)
- [x] Contact and company CRUD
- [x] Interaction logging with follow-up dates
- [x] Job posting model and manual entry
- [x] Smart matching engine
- [x] Dashboard API
- [x] Seed data with real contacts

### Phase 2 — Droids Should Build
- [ ] React dashboard with contact list, job feed, match alerts
- [ ] Job scraper workers (LinkedIn, Greenhouse, Lever)
- [ ] Outreach message generator (integrates profile data)
- [ ] CSV import for bulk contact upload
- [ ] Email reminders for stale follow-ups

### Phase 3 — Stretch
- [ ] LinkedIn profile enrichment
- [ ] Company research auto-fetcher
- [ ] Application tracker (applied, interview, offer stages)
- [ ] Calendar integration for interview scheduling
