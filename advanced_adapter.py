# advanced_adapter.py
import asyncio
from typing import Dict, Any, List, Tuple, Optional
from urllib.parse import urlparse

from advance_scraper import scrape_company  # uses your advanced scraper

def _ensure_http(website: str) -> str:
    if not website: return ""
    website = str(website).strip()
    if not website.startswith(("http://", "https://")):
        website = "https://" + website
    return website.rstrip("/")

def _get_company_website(lead: Dict[str, Any]) -> str:
    return _ensure_http(
        lead.get("company_website")
        or lead.get("Company Website")
        or lead.get("website")
        or lead.get("Website")
        or lead.get("Company_Website")
        or lead.get("website_url")
        or ""
    )

class AdvancedScraperAdapter:
    """
    Adapter that exposes the same async method your agent expects:
      research_lead(lead) -> dict with keys:
        - research_confidence
        - recent_events
        - hiring_signals { open_roles_count, sources }
        - raw_pages { page_type: {...} }
    Internally calls advance_scraper.scrape_company(base_url)
    """
    async def research_lead(self, lead: Dict[str, Any]) -> Dict[str, Any]:
        base = _get_company_website(lead)
        if not base:
            return {
                "research_confidence": 0,
                "recent_events": [],
                "hiring_signals": {"open_roles_count": 0, "sources": []},
                "raw_pages": {},
            }
        data = await scrape_company(base)  # already returns the shape you need
        return data
