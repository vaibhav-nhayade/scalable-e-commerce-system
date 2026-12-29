
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from api.app.core.database import get_db


router = APIRouter(
    prefix="/api/v1/health",
    tags=["Health"],
)


@router.get("/db")
def database_health_check(
    db: Session = Depends(get_db),
):
    """
    Verify PostgreSQL connectivity through the API.
    """

    try:
        database_name = db.execute(
            text("SELECT current_database()")
        ).scalar_one()

        return {
            "status": "healthy",
            "database": "connected",
            "database_name": database_name,
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "unhealthy",
                "database": "disconnected",
                "message": "Database connection failed.",
            },
        )
