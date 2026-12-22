"""Database tables. The shapes the API accepts and returns are in `schemas.py`."""

from datetime import date, datetime, timezone

from sqlmodel import Field, Relationship, SQLModel


class Friend(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    notes: list["Note"] = Relationship(back_populates="friend", cascade_delete=True)
    occasions: list["Occasion"] = Relationship(back_populates="friend", cascade_delete=True)


class Note(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    friend_id: int = Field(foreign_key="friend.id", ondelete="CASCADE")
    text: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    friend: Friend = Relationship(back_populates="notes")


class Occasion(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    friend_id: int = Field(foreign_key="friend.id", ondelete="CASCADE")
    name: str
    date: date
    friend: Friend = Relationship(back_populates="occasions")
