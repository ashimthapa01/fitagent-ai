
from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import String, Text, DateTime, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Exercise(Base):
    __tablename__ = "exercises"

    id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid4
    )

    name: Mapped[str] = mapped_column(
        String(120),
        unique=True,
        nullable=False
    )

    muscle_group: Mapped[str] = mapped_column(
        String(50),
        index=True,
        nullable=False
    )

    exercise_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    equipment: Mapped[str] = mapped_column(
        String(50),
        index=True,
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
