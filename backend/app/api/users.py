
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.database import get_db
from app.models import User
from app.schemas.auth import UserResponse
from app.schemas.profile import (
    ProfileUpdate,
    ProfileResponse
)
from app.services.profile import (
    get_profile,
    update_profile
)


router = APIRouter(
    prefix="/api/v1/users",
    tags=["Users"]
)


@router.get("/me", response_model=UserResponse)
def read_current_user(
    current_user: User = Depends(get_current_user)
):
    return current_user


@router.get(
    "/me/profile",
    response_model=ProfileResponse
)
def read_fitness_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = get_profile(db, current_user.id)

    if profile is None:
        raise HTTPException(
            status_code=404,
            detail="Fitness profile not found"
        )

    return profile


@router.patch(
    "/me/profile",
    response_model=ProfileResponse
)
def edit_fitness_profile(
    payload: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = get_profile(db, current_user.id)

    if profile is None:
        raise HTTPException(
            status_code=404,
            detail="Fitness profile not found"
        )

    return update_profile(db, profile, payload)
