from fastapi import APIRouter, Depends

from app.dependencies import get_current_user
from app.models import User
from app.schemas import UserOut

router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
    "/me",
    response_model=UserOut,
    summary="Get the logged-in user's profile",
    responses={401: {"description": "Missing, invalid or expired token"}},
)
def read_me(current_user: User = Depends(get_current_user)):
    return current_user