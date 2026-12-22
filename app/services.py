"""Business logic. Knows nothing about HTTP: it raises its own exceptions and
the routers turn them into responses.
"""

from collections.abc import Sequence

from sqlmodel import Session

from . import gift_suggestions, repository
from .models import Friend, Note, Occasion
from .schemas import FriendCreate, GiftSuggestions, NoteCreate, OccasionCreate


class FriendNotFound(Exception):
    """There is no friend with this id."""


def list_friends(session: Session) -> Sequence[Friend]:
    return repository.list_friends(session)


def get_friend(session: Session, friend_id: int) -> Friend:
    """Raise `FriendNotFound` when there is no friend with this id."""
    friend = repository.get_friend(session, friend_id)
    if friend is None:
        raise FriendNotFound
    return friend


def create_friend(session: Session, data: FriendCreate) -> Friend:
    return repository.add_friend(session, name=data.name)


def delete_friend(session: Session, friend_id: int) -> None:
    """Raise `FriendNotFound` when there is no friend with this id."""
    repository.delete_friend(session, get_friend(session, friend_id))


def add_note(session: Session, friend_id: int, data: NoteCreate) -> Note:
    """Raise `FriendNotFound` when there is no friend with this id."""
    get_friend(session, friend_id)
    return repository.add_note(session, friend_id=friend_id, text=data.text)


def add_occasion(session: Session, friend_id: int, data: OccasionCreate) -> Occasion:
    """Raise `FriendNotFound` when there is no friend with this id."""
    get_friend(session, friend_id)
    return repository.add_occasion(
        session, friend_id=friend_id, name=data.name, date=data.date
    )


def suggest_gifts(
    session: Session, friend_id: int, occasion: str | None = None, budget: int = 80
) -> GiftSuggestions:
    """Gift ideas for a friend, from their notes and occasions.

    Raise `FriendNotFound` when there is no friend with this id. Errors from
    the Claude call (see `gift_suggestions.py`) pass through unchanged.
    """
    friend = get_friend(session, friend_id)
    ideas = gift_suggestions.suggest_gifts(friend, occasion=occasion, budget=budget)
    return GiftSuggestions(friend=friend.name, ideas=ideas)
