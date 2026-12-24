"""API shapes: what the endpoints accept and return.

The database tables are in `models.py`.
"""

from datetime import date, datetime

from sqlmodel import Field, SQLModel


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

class GiftIdea(SQLModel):
    gift: str = Field(description="Short name of the gift")
    why: str = Field(description="One sentence on why it suits this friend")
    based_on_note: str = Field(description="The note this idea comes from, quoted exactly")
    price_sgd: float = Field(description="Price in Singapore dollars")
    product: str | None = Field(
        description="Exact product name from search_products, or null if the price is an estimate"
    )

class GiftSuggestions(SQLModel):
    friend: str
    ideas: list[GiftIdea]
