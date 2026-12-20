
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.api.dependencies import get_current_user
from app.schemas.exercise import (
    ExerciseResponse,
    ExerciseListResponse
)
from app.services.exercise import (
    list_exercises,
    get_exercise
)


router = APIRouter(
    prefix="/api/v1/exercises",
    tags=["Exercises"],
    dependencies=[Depends(get_current_user)]
)


@router.get("", response_model=ExerciseListResponse)
def read_exercises(
    q: str | None = Query(default=None, max_length=120),
    muscle_group: str | None = Query(default=None, max_length=50),
    equipment: str | None = Query(default=None, max_length=50),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    return list_exercises(
        db,
        q=q,
        muscle_group=muscle_group,
        equipment=equipment,
        limit=limit,
        offset=offset
    )


@router.get(
    "/{exercise_id}",
    response_model=ExerciseResponse
)
def read_exercise(
    exercise_id: UUID,
    db: Session = Depends(get_db)
):
    exercise = get_exercise(db, exercise_id)

    if exercise is None:
        raise HTTPException(
            status_code=404,
            detail="Exercise not found"
        )

    return exercise
