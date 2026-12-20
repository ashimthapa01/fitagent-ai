
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.auth import UserRegister, UserResponse
from app.services.auth import (
    register_user,
    DuplicateEmailError
)


router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register(
    payload: UserRegister,
    db: Session = Depends(get_db)
):
    try:
        return register_user(db, payload)

    except DuplicateEmailError:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )
