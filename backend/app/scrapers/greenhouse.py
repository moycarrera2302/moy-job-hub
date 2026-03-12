"""
Greenhouse Job Board Scraper
Greenhouse provides public JSON APIs for company job boards.
URL pattern: https://boards-api.greenhouse.io/v1/boards/{board_token}/jobs
"""
import httpx
from datetime import datetime, timezone
from typing import Optional
from app.models import Job, Company
from app.config import get_settings

settings = get_settings()


async def scrape_greenhouse_jobs(
    board_token: str,
    company: Company,
) -> list[dict]:
    """
    Fetch jobs from a Greenhouse public board API.

    Args:
        board_token: The company's Greenhouse board token (e.g., "zendesk")
        company: The Company model instance

    Returns:
        List of job dicts ready to be inserted into the database.
    """
    url = f"https://boards-api.greenhouse.io/v1/boards/{board_token}/jobs"
    results = []

    async with httpx.AsyncClient(timeout=30) as client:
        try:
            response = await client.get(url, params={"content": "true"})
            response.raise_for_status()
            data = response.json()
        except (httpx.HTTPError, ValueError) as e:
            print(f"Error scraping Greenhouse for {board_token}: {e}")
            return []

    jobs = data.get("jobs", [])

    for job_data in jobs:
        title = job_data.get("title", "")

        # Filter by target roles
        if not _matches_target_role(title):
            continue

        location = job_data.get("location", {}).get("name", "")
        posted_at = job_data.get("updated_at")

        if posted_at:
            try:
                posted_at = datetime.fromisoformat(posted_at.replace("Z", "+00:00"))
            except ValueError:
                posted_at = None

        # Extract description text (strip HTML tags simply)
        description_html = job_data.get("content", "")
        description = _strip_html(description_html)

        results.append({
            "title": title,
            "url": job_data.get("absolute_url", ""),
            "location": location,
            "description": description[:5000],  # Truncate
            "posted_at": posted_at,
            "source": "greenhouse",
            "external_id": str(job_data.get("id", "")),
            "company_id": company.id,
            "tags": _extract_tags(title),
        })

    return results


def _matches_target_role(title: str) -> bool:
    """Check if a job title loosely matches our target roles."""
    title_lower = title.lower()
    keywords = [
        "product manager", "product management",
        "npi", "new product",
        "product development", "product engineer",
        "business analyst", "strategy analyst",
        "program manager", "technical pm",
        "associate pm", "apm",
        "hardware engineer", "mechatronics",
    ]
    return any(kw in title_lower for kw in keywords)


def _extract_tags(title: str) -> list[str]:
    """Extract relevant tags from job title."""
    title_lower = title.lower()
    tags = []
    tag_map = {
        "apm": ["associate", "apm"],
        "product_manager": ["product manager", "product management"],
        "npi": ["npi", "new product introduction"],
        "hardware": ["hardware", "mechatronics", "mechanical"],
        "remote": ["remote"],
        "entry_level": ["entry", "associate", "junior", "early career"],
    }
    for tag, keywords in tag_map.items():
        if any(kw in title_lower for kw in keywords):
            tags.append(tag)
    return tags


def _strip_html(html: str) -> str:
    """Simple HTML tag stripper (no dependencies)."""
    import re
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text).strip()
    return text
