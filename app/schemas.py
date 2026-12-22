"""API shapes: what the endpoints accept and return.

The database tables are in `models.py`.
"""

from datetime import date, datetime

from sqlmodel import SQLModel


# Request shapes (no id, no friend_id: those come from the URL or the database).
class FriendCreate(SQLModel):
    name: str


class NoteCreate(SQLModel):
    text: str


class OccasionCreate(SQLModel):
    name: str
    date: date


# Response shapes.
class NoteRead(SQLModel):
    id: int
    friend_id: int
    text: str
    created_at: datetime


class OccasionRead(SQLModel):
    id: int
    friend_id: int
    name: str
    date: date


class FriendRead(SQLModel):
    id: int
    name: str
    notes: list[NoteRead] = []
    occasions: list[OccasionRead] = []


class GiftSuggestions(SQLModel):
    friend: str
    ideas: str
