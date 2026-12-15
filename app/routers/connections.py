from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Connection, User
from app.schemas import ConnectionCreate, ConnectionOut, ConnectionRespond

router = APIRouter(prefix="/connections", tags=["Connections"])


@router.post("/", response_model=ConnectionOut, status_code=status.HTTP_201_CREATED, summary="Send a teammate/collaboration request")
def create_connection(
    payload: ConnectionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if payload.receiver_id == current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot connect with yourself")

    receiver = db.query(User).filter(User.id == payload.receiver_id).first()
    if not receiver:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target student not found")

    existing = (
        db.query(Connection)
        .filter(
            Connection.requester_id == current_user.id,
            Connection.receiver_id == payload.receiver_id,
            Connection.post_id == payload.post_id,
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Connection request already sent")

    conn = Connection(
        requester_id=current_user.id,
        receiver_id=payload.receiver_id,
        post_id=payload.post_id,
        message=payload.message,
    )
    db.add(conn)
    db.commit()
    db.refresh(conn)
    return conn


@router.get("/", response_model=list[ConnectionOut], summary="List all incoming and outgoing connections")
def list_my_connections(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(Connection)
        .filter(or_(Connection.requester_id == current_user.id, Connection.receiver_id == current_user.id))
        .order_by(Connection.created_at.desc())
        .all()
    )


@router.patch("/{connection_id}", response_model=ConnectionOut, summary="Accept or reject a connection request")
def respond_to_connection(
    connection_id: int,
    payload: ConnectionRespond,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    conn = db.query(Connection).filter(Connection.id == connection_id).first()
    if not conn:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Connection request not found")
    if conn.receiver_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the receiver can respond to this request")

    conn.status = payload.status
    db.commit()
    db.refresh(conn)
    return conn

