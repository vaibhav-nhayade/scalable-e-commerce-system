
from fastapi import FastAPI
from datetime import datetime, timezone


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

app = FastAPI(
    title="Scalable E-Commerce API",
    description=(
        "Backend API for an intelligent e-commerce "
        "platform with personalized product recommendations."
    ),
    version="1.0.0",
)


# --------------------------------------------------
# ROOT ENDPOINT
# --------------------------------------------------

@app.get("/", tags=["General"])
def root():
    """
    Root endpoint providing basic API information.
    """

    return {
        "message": "Welcome to Scalable E-Commerce API",
        "version": app.version,
        "documentation": "/docs",
        "status": "running",
    }


# --------------------------------------------------
# HEALTH CHECK ENDPOINT
# --------------------------------------------------

@app.get("/api/v1/health", tags=["Health"])
def health_check():
    """
    Check whether the API application is running.
    """

    return {
        "status": "healthy",
        "service": "Scalable E-Commerce API",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
