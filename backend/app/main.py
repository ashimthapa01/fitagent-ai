from app.api.auth import router as auth_router
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from app.api.users import router as users_router
from app.api.exercises import router as exercises_router


from app.database import get_engine


app = FastAPI(
    title="FitAgent AI API",
    description="Agentic AI-powered fitness intelligence platform",
    version="0.1.0"
)

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(exercises_router)


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request, exc):
    errors = [
        {
            "loc": error["loc"],
            "msg": error["msg"],
            "type": error["type"]
        }
        for error in exc.errors()
    ]

    return JSONResponse(
        status_code=422,
        content={"detail": errors}
    )


@app.get("/")
def root():
    return {
        "message": "Welcome to FitAgent AI",
        "version": "0.1.0"
    }


@app.get("/api/v1/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": "FitAgent AI Backend"
    }


@app.get("/api/v1/health/db", tags=["Health"])
def database_health():
    try:
        with get_engine().connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected"
        }

    except (SQLAlchemyError, RuntimeError):
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )
