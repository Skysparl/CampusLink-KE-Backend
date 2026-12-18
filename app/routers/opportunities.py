from datetime import datetime, timezone
import os
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, require_admin
from app.models import Opportunity, User
from app.schemas import OpportunityCreate, OpportunityOut
from app.services.scraper import MOCK_SCRAPED_OPPORTUNITIES, fetch_kenyan_campus_opportunities

router = APIRouter(prefix="/opportunities", tags=["Opportunities"])

def _use_mock() -> bool:
    return os.getenv("USE_MOCK_DATA", "false").lower() == "true"

@router.get("/", response_model=list[OpportunityOut], summary="List verified campus opportunities")
def list_opportunities(
    opportunity_type: str | None = Query(default=None),
    verified_only: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    if _use_mock():
        return [
            {
                "id": idx + 1,
                "posted_by": 1,
                "created_at": datetime.now(timezone.utc),
                **item,
            }
            for idx, item in enumerate(MOCK_SCRAPED_OPPORTUNITIES)
            if (not opportunity_type or item["opportunity_type"] == opportunity_type.lower())
            and (not verified_only or item["is_verified"])
        ]

    query = db.query(Opportunity)
    if opportunity_type:
        query = query.filter(Opportunity.opportunity_type == opportunity_type.lower())
    if verified_only:
        query = query.filter(Opportunity.is_verified.is_(True))
    return query.order_by(Opportunity.deadline.asc()).all()

@router.post("/", response_model=OpportunityOut, status_code=status.HTTP_201_CREATED, summary="Create an opportunity")
def create_opportunity(
    payload: OpportunityCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    existing = db.query(Opportunity).filter(Opportunity.application_url == payload.application_url).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Opportunity URL already posted")

    opp = Opportunity(
        **payload.model_dump(),
        # Email ownership is never checked, so a posted opportunity starts unverified.
        is_verified=False,
        posted_by=current_user.id,
    )
    db.add(opp)
    db.commit()
    db.refresh(opp)
    return opp

@router.patch("/{opportunity_id}/verify", response_model=OpportunityOut, summary="Verify an opportunity")
def verify_opportunity(
    opportunity_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    opp = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Opportunity not found")

    opp.is_verified = True
    db.commit()
    db.refresh(opp)
    return opp

@router.post("/scrape", response_model=list[OpportunityOut], summary="Scrape and import campus opportunities")
def scrape_opportunities(
    source_url: str | None = Query(default=None),
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    scraped = fetch_kenyan_campus_opportunities(source_url=source_url)
    saved = []

    for item in scraped:
        existing = db.query(Opportunity).filter(Opportunity.application_url == item["application_url"]).first()
        if existing:
            saved.append(existing)
            continue

        opp = Opportunity(**item, posted_by=admin.id)
        db.add(opp)
        db.commit()
        db.refresh(opp)
        saved.append(opp)

    return saved

