
from datetime import datetime, timezone

from fastapi import FastAPI

from api.app.routes.health import router as health_router

from api.app.routes.products import router as products_router


from api.app.core.exceptions import register_exception_handlers
# register_exception_handlers(app)

from api.app.routes.recommendations import (
    router as recommendations_router,
)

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
register_exception_handlers(app)

# --------------------------------------------------
# APPLICATION ROUTERS
# --------------------------------------------------

app.include_router(health_router)
app.include_router(recommendations_router)
app.include_router(products_router)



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
# APPLICATION HEALTH CHECK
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
