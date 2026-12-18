from datetime import datetime, timezone
import os
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Post, User
from app.schemas import PostCreate, PostOut, PostUpdate

router = APIRouter(prefix="/posts", tags=["Posts"])


def _use_mock() -> bool:
    return os.getenv("USE_MOCK_DATA", "false").lower() == "true"


def _with_authors(db: Session, posts: list[Post]) -> list[PostOut]:
    """Attach each author's name and school, using one query for all of them."""
    ids = {p.author_id for p in posts}
    authors = {u.id: u for u in db.query(User).filter(User.id.in_(ids)).all()} if ids else {}
    out = []
    for p in posts:
        item = PostOut.model_validate(p)
        author = authors.get(p.author_id)
        if author:
            item.author_name = author.full_name
            item.author_school = author.school
        out.append(item)
    return out


@router.get("/", response_model=list[PostOut], summary="List campus ideas and teammate posts")
def list_posts(
    post_type: str | None = Query(default=None, description="Filter by idea, teammate_request, or discussion"),
    status_filter: str | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
):
    if _use_mock():
        return [
            {
                "id": 1,
                "author_id": 1,
                "post_type": "teammate_request",
                "title": "JKUAT AgriTech IoT Smart Irrigation App",
                "content": "Looking for a React frontend dev and hardware enthusiast for the upcoming Nairobi hackathon.",
                "roles_needed": "React Developer, UI/UX Designer",
                "status": "open",
                "created_at": datetime.now(timezone.utc),
            }
        ]

    query = db.query(Post)
    if post_type:
        query = query.filter(Post.post_type == post_type)
    if status_filter:
        query = query.filter(Post.status == status_filter)
    return _with_authors(db, query.order_by(Post.created_at.desc()).all())


@router.post("/", response_model=PostOut, status_code=status.HTTP_201_CREATED, summary="Create a new post")
def create_post(
    payload: PostCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    post = Post(
        author_id=current_user.id,
        post_type=payload.post_type,
        title=payload.title,
        content=payload.content,
        roles_needed=payload.roles_needed,
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return _with_authors(db, [post])[0]


@router.get("/{post_id}", response_model=PostOut, summary="Get a single post by ID")
def get_post(post_id: int, db: Session = Depends(get_db)):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    return _with_authors(db, [post])[0]


@router.patch("/{post_id}", response_model=PostOut, summary="Update your post")
def update_post(
    post_id: int,
    payload: PostUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    if post.author_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to edit this post")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(post, field, value)

    db.commit()
    db.refresh(post)
    return _with_authors(db, [post])[0]


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete your post")
def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    if post.author_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this post")

    db.delete(post)
    db.commit()

