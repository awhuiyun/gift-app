"""The database connection. Queries live in `repository.py`."""

from sqlmodel import Session, SQLModel, create_engine

from . import models  # noqa: F401  (registers the tables on SQLModel.metadata)
from .config import DATABASE_URL

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})


def create_tables() -> None:
    SQLModel.metadata.create_all(engine)


def get_session():
    """One database session per request; routes ask for it with `Depends`."""
    with Session(engine) as session:
        yield session
