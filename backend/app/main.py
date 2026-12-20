
from fastapi import FastAPI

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
