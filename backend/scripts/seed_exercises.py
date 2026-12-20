
from uuid import uuid4

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.database import get_engine
from app.models.exercise import Exercise


EXERCISES = [
    ("Barbell Bench Press", "chest", "barbell"),
    ("Incline Dumbbell Press", "chest", "dumbbells"),
    ("Cable Fly", "chest", "cable"),
    ("Push-up", "chest", "bodyweight"),
    ("Lat Pulldown", "back", "machine"),
    ("Seated Cable Row", "back", "cable"),
    ("Barbell Row", "back", "barbell"),
    ("Dumbbell Shoulder Press", "shoulders", "dumbbells"),
    ("Dumbbell Lateral Raise", "shoulders", "dumbbells"),
    ("Barbell Back Squat", "quads", "barbell"),
    ("Leg Press", "quads", "machine"),
    ("Romanian Deadlift", "hamstrings", "barbell"),
    ("Leg Curl", "hamstrings", "machine"),
    ("Standing Calf Raise", "calves", "machine"),
    ("Dumbbell Biceps Curl", "biceps", "dumbbells"),
    ("Cable Triceps Pushdown", "triceps", "cable"),
    ("Glute Bridge", "glutes", "bodyweight"),
    ("Abdominal Crunch", "core", "bodyweight"),
]


def seed_exercises():
    rows = [
        {
            "id": uuid4(),
            "name": name,
            "muscle_group": muscle_group,
            "exercise_type": "strength",
            "equipment": equipment
        }
        for name, muscle_group, equipment in EXERCISES
    ]

    statement = (
        insert(Exercise)
        .values(rows)
        .on_conflict_do_nothing(index_elements=["name"])
        .returning(Exercise.id)
    )

    with Session(get_engine()) as session:
        inserted = session.execute(statement).scalars().all()
        session.commit()

    print(f"Inserted {len(inserted)} exercises.")


if __name__ == "__main__":
    seed_exercises()
