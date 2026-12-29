
from collections.abc import Generator

from sqlalchemy.orm import Session, sessionmaker

from src.database.connection import engine


# --------------------------------------------------
# DATABASE SESSION FACTORY
# --------------------------------------------------

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


# --------------------------------------------------
# FASTAPI DATABASE DEPENDENCY
# --------------------------------------------------

def get_db() -> Generator[Session, None, None]:
    """
    Create a database session for an API request.

    The session is automatically closed after
    the request is completed.
    """

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()
