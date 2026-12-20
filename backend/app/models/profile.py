
from uuid import UUID, uuid4
from datetime import datetime

from sqlalchemy import (
    String,
    DateTime,
    ForeignKey,
    Uuid,
    CheckConstraint,
    func,
    text
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class UserProfile(Base):
    __tablename__ = "user_profiles"

    __table_args__ = (
        CheckConstraint(
            "preferred_weight_unit IN ('kg', 'lb')",
            name="ck_profiles_weight_unit"
        ),
    )

    id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid4
    )

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )

    display_name: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    experience_level: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True
    )

    fitness_goal: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    equipment_preferences: Mapped[dict] = mapped_column(
        JSONB,
        default=dict,
        server_default=text("'{}'::jsonb")
    )

    timezone: Mapped[str] = mapped_column(
        String(64),
        server_default="UTC"
    )

    preferred_weight_unit: Mapped[str] = mapped_column(
        String(2),
        server_default="lb"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
