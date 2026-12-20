
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import User, UserProfile
from app.schemas.auth import UserRegister, UserLogin
from app.core.security import hash_password, verify_password


class DuplicateEmailError(Exception):
    pass


def register_user(db: Session, payload: UserRegister) -> User:
    email = str(payload.email).strip().lower()

    existing_user = db.scalar(
        select(User).where(User.email == email)
    )

    if existing_user:
        raise DuplicateEmailError()

    user = User(
        email=email,
        password_hash=hash_password(
            payload.password.get_secret_value()
        )
    )

    try:
        db.add(user)
        db.flush()

        profile = UserProfile(user_id=user.id)
        db.add(profile)

        db.commit()

    except IntegrityError as exc:
        db.rollback()

        if getattr(exc.orig, "sqlstate", None) == "23505":
            if db.scalar(
                select(User.id).where(User.email == email)
            ) is not None:
                raise DuplicateEmailError() from exc

        raise

    db.refresh(user)

    return user


DUMMY_PASSWORD_HASH = hash_password(
    "not-an-account-password"
)


def authenticate_user(
    db: Session,
    payload: UserLogin
) -> User | None:

    email = str(payload.email).strip().lower()

    user = db.scalar(
        select(User).where(User.email == email)
    )

    password = payload.password.get_secret_value()

    if user is None:
        verify_password(password, DUMMY_PASSWORD_HASH)
        return None

    if not verify_password(password, user.password_hash):
        return None

    return user
