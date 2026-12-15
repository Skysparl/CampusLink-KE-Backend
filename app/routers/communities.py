from datetime import datetime, timezone
import os
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Community, CommunityMember, User
from app.schemas import CommunityCreate, CommunityMemberOut, CommunityOut

router = APIRouter(prefix="/communities", tags=["Communities"])

def _use_mock() -> bool:
    return os.getenv("USE_MOCK_DATA", "false").lower() == "true"

@router.get("/", response_model=list[CommunityOut], summary="List campus communities")
def list_communities(
    school: str | None = Query(default=None),
    category: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    if _use_mock():
        return [
            {
                "id": 1,
                "name": "JKUAT Tech & AI Innovators",
                "school": "JKUAT",
                "category": "Tech",
                "description": "Student builders collaborating on AI, IoT, and open-source software.",
                "created_by": 1,
                "created_at": datetime.now(timezone.utc),
            }
        ]

    query = db.query(Community)
    if school:
        query = query.filter(Community.school == school)
    if category:
        query = query.filter(Community.category == category)
    return query.order_by(Community.created_at.desc()).all()

@router.post("/", response_model=CommunityOut, status_code=status.HTTP_201_CREATED, summary="Create a campus community")
def create_community(
    payload: CommunityCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    existing = db.query(Community).filter(Community.name == payload.name).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Community name already exists")

    community = Community(**payload.model_dump(), created_by=current_user.id)
    db.add(community)
    db.commit()
    db.refresh(community)

    creator_membership = CommunityMember(user_id=current_user.id, community_id=community.id, role="admin")
    db.add(creator_membership)
    db.commit()
    return community

@router.post("/{community_id}/join", response_model=CommunityMemberOut, status_code=status.HTTP_201_CREATED, summary="Join a community")
def join_community(
    community_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    community = db.query(Community).filter(Community.id == community_id).first()
    if not community:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Community not found")

    existing = (
        db.query(CommunityMember)
        .filter(CommunityMember.user_id == current_user.id, CommunityMember.community_id == community_id)
        .first()
    )
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Already a member of this community")

    membership = CommunityMember(user_id=current_user.id, community_id=community_id, role="member")
    db.add(membership)
    db.commit()
    db.refresh(membership)
    return membership

