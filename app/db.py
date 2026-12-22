"""The database connection. Queries live in `repository.py`."""

from typing import Annotated

from fastapi import Depends
from sqlmodel import Session, SQLModel, create_engine

from . import models  # noqa: F401  (registers the tables on SQLModel.metadata)
from .config import DATABASE_URL

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})


def create_tables() -> None:
    SQLModel.metadata.create_all(engine)


def get_session():
    """One database session per request; routes ask for it with `SessionDep`."""
    with Session(engine) as session:
        yield session


# What routes type their `session` parameter with to get the request's session.
SessionDep = Annotated[Session, Depends(get_session)]
