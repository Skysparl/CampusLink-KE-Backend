from datetime import datetime, timedelta, timezone
import httpx
from bs4 import BeautifulSoup

MOCK_SCRAPED_OPPORTUNITIES = [
    {
        "title": "2027 Graduate Trainee Programme — Technology & Digital",
        "organization": "KCB Bank Kenya",
        "opportunity_type": "internship",
        "location": "Nairobi",
        "application_url": "https://kcbgroup.com",
        "deadline": datetime.now(timezone.utc) + timedelta(days=21),
        "is_verified": True,
    },
    {
        "title": "ICT & Software Development Industrial Attachment",
        "organization": "Equity Group Foundation",
        "opportunity_type": "attachment",
        "location": "Nairobi",
        "application_url": "https://equitygroupholdings.com",
        "deadline": datetime.now(timezone.utc) + timedelta(days=14),
        "is_verified": True,
    },
    {
        "title": "Nairobi University FinTech & AI Hackathon",
        "organization": "iHub Nairobi",
        "opportunity_type": "hackathon",
        "location": "Nairobi / Hybrid",
        "application_url": "https://ihub.co.ke",
        "deadline": datetime.now(timezone.utc) + timedelta(days=10),
        "is_verified": True,
    },
]

def parse_opportunities_html(html: str, base_url: str = "") -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    results = []

    for card in soup.select("article.opportunity-card"):
        title_el = card.select_one("h2, h3, .title")
        org_el = card.select_one(".organization, .company")
        type_el = card.select_one(".type")
        loc_el = card.select_one(".location")
        link_el = card.select_one("a[href]")

        if not (title_el and org_el and link_el):
            continue

        href = link_el["href"].strip()
        if href.startswith("/") and base_url:
            href = f"{base_url.rstrip('/')}{href}"

        results.append({
            "title": title_el.get_text(strip=True),
            "organization": org_el.get_text(strip=True),
            "opportunity_type": type_el.get_text(strip=True).lower() if type_el else "internship",
            "location": loc_el.get_text(strip=True) if loc_el else "Nairobi / Remote",
            "application_url": href,
            "deadline": datetime.now(timezone.utc) + timedelta(days=30),
            "is_verified": False,
        })
    return results

def fetch_kenyan_campus_opportunities(source_url: str | None = None) -> list[dict]:
    if not source_url:
        return MOCK_SCRAPED_OPPORTUNITIES

    with httpx.Client(timeout=10.0, follow_redirects=True) as client:
        response = client.get(source_url)
        response.raise_for_status()
        parsed = parse_opportunities_html(response.text, base_url=source_url)
        return parsed or MOCK_SCRAPED_OPPORTUNITIES

