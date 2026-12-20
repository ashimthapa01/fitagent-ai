
# FitAgent AI - Database Design

## 1. Database Overview

Database: PostgreSQL
ORM: SQLAlchemy
Schema migrations: Alembic

The database stores user accounts, fitness preferences,
workout plans, training history, recovery observations,
and meal journal entries.

## 2. Entity Relationship Diagram

```mermaid
erDiagram
    USERS ||--o| USER_PROFILES : has
    USERS ||--o{ WORKOUT_PLANS : creates
    USERS ||--o{ WORKOUT_SESSIONS : logs
    USERS ||--o{ RECOVERY_LOGS : records
    USERS ||--o{ MEAL_LOGS : records
    WORKOUT_PLANS ||--o{ PLAN_EXERCISES : contains
    EXERCISES ||--o{ PLAN_EXERCISES : references
    WORKOUT_PLANS o|--o{ WORKOUT_SESSIONS : follows
    WORKOUT_SESSIONS ||--o{ WORKOUT_SETS : contains
    EXERCISES ||--o{ WORKOUT_SETS : references
```

## 3. Table Definitions

### users
- id: UUID, primary key
- email: VARCHAR, unique, not null
- password_hash: VARCHAR, not null
- created_at: TIMESTAMPTZ
- updated_at: TIMESTAMPTZ

### user_profiles
- id: UUID, primary key
- user_id: UUID, unique foreign key
- display_name: VARCHAR
- experience_level: VARCHAR
- fitness_goal: VARCHAR
- equipment_preferences: JSONB
- timezone: VARCHAR
- preferred_weight_unit: VARCHAR
- created_at: TIMESTAMPTZ
- updated_at: TIMESTAMPTZ

### exercises
- id: UUID, primary key
- name: VARCHAR
- muscle_group: VARCHAR
- exercise_type: VARCHAR
- equipment: VARCHAR
- description: TEXT
- created_at: TIMESTAMPTZ

### workout_plans
- id: UUID, primary key
- user_id: UUID, foreign key
- name: VARCHAR
- description: TEXT
- created_at: TIMESTAMPTZ
- updated_at: TIMESTAMPTZ

### plan_exercises
- id: UUID, primary key
- plan_id: UUID, foreign key
- exercise_id: UUID, foreign key
- position: INTEGER
- target_sets: INTEGER
- target_reps: INTEGER
- target_weight_kg: DECIMAL, nullable

### workout_sessions
- id: UUID, primary key
- user_id: UUID, foreign key
- plan_id: UUID, nullable foreign key
- started_at: TIMESTAMPTZ
- completed_at: TIMESTAMPTZ, nullable
- notes: TEXT

### workout_sets
- id: UUID, primary key
- session_id: UUID, foreign key
- exercise_id: UUID, foreign key
- position: INTEGER
- reps: INTEGER
- weight_kg: DECIMAL, nullable
- created_at: TIMESTAMPTZ

### recovery_logs
- id: UUID, primary key
- user_id: UUID, foreign key
- log_date: DATE
- sleep_hours: DECIMAL
- energy_level: INTEGER
- soreness_level: INTEGER
- notes: TEXT

### meal_logs
- id: UUID, primary key
- user_id: UUID, foreign key
- meal_type: VARCHAR
- description: TEXT
- logged_at: TIMESTAMPTZ

## 4. Future AI Tables

These tables will be introduced through migrations
when AI functionality is implemented:

- conversations
- messages
- user_memory
- knowledge_documents
- knowledge_chunks

Knowledge chunks will contain embeddings generated
by the selected embedding model.

## 5. Constraints

- Each account must have a unique normalized email.
- Each user can have one fitness profile.
- Repetition and set counts must be positive.
- Recorded external weights cannot be negative.
- Recovery energy and soreness ratings use a 1-5 scale.
- Recovery logs are unique per user and calendar date.
- Each workout set has a unique position within its session.
- Foreign keys must enforce referential integrity.
- Linked workout plans must belong to the session owner.

## 6. Indexing Strategy

- Unique index on users.email
- Unique index on user_profiles.user_id
- Index on workout_plans.user_id
- Index on workout_sessions.user_id and started_at
- Index on workout_sets.session_id and exercise_id
- Unique index on recovery_logs.user_id and log_date
- Index on meal_logs.user_id and logged_at

## 7. Data Security

- Store password hashes, never plaintext passwords.
- Isolate user-owned data using authenticated user IDs.
- Validate ownership when linking records.
- Store timestamps in UTC.
- Do not commit production data to GitHub.
- Support account data deletion.

## 8. Design Decisions

UUIDs are used for primary keys.

External weights are stored in kilograms internally,
with conversion to pounds in the frontend when required.

Workout progress is calculated from historical set data,
rather than storing duplicate progress statistics.

Schema changes are managed using Alembic migrations.
