
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import UserProfile
from app.schemas.profile import ProfileUpdate


def get_profile(
    db: Session,
    user_id: UUID
) -> UserProfile | None:

    return db.scalar(
        select(UserProfile).where(
            UserProfile.user_id == user_id
        )
    )


def update_profile(
    db: Session,
    profile: UserProfile,
    payload: ProfileUpdate
) -> UserProfile:

    changes = payload.model_dump(exclude_unset=True)

    for field, value in changes.items():
        setattr(profile, field, value)

    db.commit()
    db.refresh(profile)

    return profile
