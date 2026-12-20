
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from fastapi import Response
from app.schemas.auth import UserLogin, TokenResponse
from app.services.auth import authenticate_user
from app.core.security import create_access_token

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


@router.post(
    "/login",
    response_model=TokenResponse
)
def login(
    payload: UserLogin,
    response: Response,
    db: Session = Depends(get_db)
):
    user = authenticate_user(db, payload)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    response.headers["Cache-Control"] = "no-store"

    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer"
    }
