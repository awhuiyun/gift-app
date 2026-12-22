"""Database access. The only file that queries or writes through the session.

Every function takes the request's session as its first argument.
"""

import datetime
from collections.abc import Sequence

from sqlmodel import Session, select

from .models import Friend, Note, Occasion


def list_friends(session: Session) -> Sequence[Friend]:
    return session.exec(select(Friend)).all()


def get_friend(session: Session, friend_id: int) -> Friend | None:
    return session.get(Friend, friend_id)


def add_friend(session: Session, *, name: str) -> Friend:
    friend = Friend(name=name)
    session.add(friend)
    session.commit()
    session.refresh(friend)
    return friend


def delete_friend(session: Session, friend: Friend) -> None:
    session.delete(friend)
    session.commit()


def add_note(session: Session, *, friend_id: int, text: str) -> Note:
    note = Note(friend_id=friend_id, text=text)
    session.add(note)
    session.commit()
    session.refresh(note)
    return note


def add_occasion(
    session: Session, *, friend_id: int, name: str, date: datetime.date
) -> Occasion:
    occasion = Occasion(friend_id=friend_id, name=name, date=date)
    session.add(occasion)
    session.commit()
    session.refresh(occasion)
    return occasion
