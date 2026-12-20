
from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.database import get_engine


app = FastAPI(
    title="FitAgent AI API",
    description="Agentic AI-powered fitness intelligence platform",
    version="0.1.0"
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
