
from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models import Exercise


def list_exercises(
    db: Session,
    q: str | None = None,
    muscle_group: str | None = None,
    equipment: str | None = None,
    limit: int = 20,
    offset: int = 0
):
    conditions = []

    if q and q.strip():
        conditions.append(
            Exercise.name.icontains(
                q.strip(),
                autoescape=True
            )
        )

    if muscle_group:
        conditions.append(
            Exercise.muscle_group == muscle_group.strip().lower()
        )

    if equipment:
        conditions.append(
            Exercise.equipment == equipment.strip().lower()
        )

    total = db.scalar(
        select(func.count())
        .select_from(Exercise)
        .where(*conditions)
    ) or 0

    statement = (
        select(Exercise)
        .where(*conditions)
        .order_by(Exercise.name)
        .limit(limit)
        .offset(offset)
    )

    exercises = db.scalars(statement).all()

    return {
        "items": exercises,
        "total": total,
        "limit": limit,
        "offset": offset
    }


def get_exercise(
    db: Session,
    exercise_id: UUID
) -> Exercise | None:

    return db.get(Exercise, exercise_id)
