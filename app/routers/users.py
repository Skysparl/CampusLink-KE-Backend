import math

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas import UserListResponse, UserOut, UserPublic, UserUpdate

router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
    "/me",
    response_model=UserOut,
    summary="Get the logged-in user's profile",
    responses={401: {"description": "Missing, invalid or expired token"}},
)
def read_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.patch(
    "/me",
    response_model=UserOut,
    summary="Update the logged-in user's profile",
    responses={401: {"description": "Missing, invalid or expired token"}},
)
def update_me(
    payload: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(current_user, field, value)
    db.commit()
    db.refresh(current_user)
    return current_user


@router.get(
    "",
    response_model=UserListResponse,
    summary="List and search student profiles (Discover)",
    responses={401: {"description": "Missing, invalid or expired token"}},
)
def list_users(
    search: str | None = Query(None, description="Matches full name or skills"),
    school: str | None = Query(None),
    course: str | None = Query(None),
    year_of_study: int | None = Query(None, ge=1, le=8),
    looking_for: str | None = Query(None),
    limit: int = Query(20, ge=1, le=50),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(User).filter(
        User.is_active.is_(True),
        User.id != current_user.id,
    )

    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(User.full_name.ilike(term), User.skills.ilike(term))
        )
    if school:
        query = query.filter(User.school.ilike(f"%{school.strip()}%"))
    if course:
        query = query.filter(User.course.ilike(f"%{course.strip()}%"))
    if year_of_study is not None:
        query = query.filter(User.year_of_study == year_of_study)
    if looking_for:
        query = query.filter(User.looking_for.ilike(f"%{looking_for.strip()}%"))

    total = query.count()
    items = (
        query.order_by(User.created_at.desc(), User.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return {
        "items": items,
        "total": total,
        "limit": limit,
        "offset": offset,
        "page": offset // limit + 1,
        "total_pages": math.ceil(total / limit) if total else 0,
        "has_next": offset + limit < total,
        "has_previous": offset > 0,
    }


@router.get(
    "/{user_id}",
    response_model=UserPublic,
    summary="Get one student's public profile",
    responses={
        401: {"description": "Missing, invalid or expired token"},
        404: {"description": "User not found"},
    },
)
def get_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user = (
        db.query(User)
        .filter(User.id == user_id, User.is_active.is_(True))
        .first()
    )
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user