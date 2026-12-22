"""HTTP endpoints for friends, their notes, occasions and gift suggestions.

Handles the request and the response only; the work is done in `services.py`.
"""

from fastapi import APIRouter, HTTPException

from .. import gift_suggestions, services
from ..db import SessionDep
from ..schemas import (
    FriendCreate,
    FriendRead,
    GiftSuggestions,
    NoteCreate,
    NoteRead,
    OccasionCreate,
    OccasionRead,
)

router = APIRouter(prefix="/friends", tags=["friends"])


def friend_not_found() -> HTTPException:
    return HTTPException(status_code=404, detail="Friend not found")


@router.get("", response_model=list[FriendRead])
def list_friends(session: SessionDep):
    return services.list_friends(session)


@router.get("/{friend_id}", response_model=FriendRead)
def get_friend(friend_id: int, session: SessionDep):
    try:
        return services.get_friend(session, friend_id)
    except services.FriendNotFound:
        raise friend_not_found()


@router.post("", response_model=FriendRead, status_code=201)
def create_friend(data: FriendCreate, session: SessionDep):
    return services.create_friend(session, data)


@router.delete("/{friend_id}", status_code=204)
def delete_friend(friend_id: int, session: SessionDep):
    try:
        services.delete_friend(session, friend_id)
    except services.FriendNotFound:
        raise friend_not_found()


@router.post("/{friend_id}/notes", response_model=NoteRead, status_code=201)
def add_note(friend_id: int, data: NoteCreate, session: SessionDep):
    try:
        return services.add_note(session, friend_id, data)
    except services.FriendNotFound:
        raise friend_not_found()


@router.post("/{friend_id}/occasions", response_model=OccasionRead, status_code=201)
def add_occasion(friend_id: int, data: OccasionCreate, session: SessionDep):
    try:
        return services.add_occasion(session, friend_id, data)
    except services.FriendNotFound:
        raise friend_not_found()


@router.post("/{friend_id}/suggestions", response_model=GiftSuggestions)
def get_gift_suggestions(
    friend_id: int,
    session: SessionDep,
    occasion: str | None = None,
    budget: int = 80,
):
    # occasion and budget are not in the path, so FastAPI reads them from the
    # query string: POST /friends/1/suggestions?occasion=birthday&budget=50
    try:
        return services.suggest_gifts(session, friend_id, occasion=occasion, budget=budget)
    except services.FriendNotFound:
        raise friend_not_found()
    except gift_suggestions.ClaudeSignInMissing:
        raise HTTPException(status_code=502, detail="Claude sign-in is missing or expired")
    except gift_suggestions.SuggestionFailed as error:
        raise HTTPException(status_code=502, detail=f"Claude call failed: {error}")
