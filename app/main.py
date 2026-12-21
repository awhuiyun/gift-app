from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from sqlmodel import Session, select

from .db import create_tables, get_session
from .models import (
    Friend, FriendCreate, FriendRead,
    Note, NoteCreate,
    Occasion, OccasionCreate,
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield

app = FastAPI(title="Gift helper", lifespan=lifespan)

def get_friend_or_404(friend_id: int, session: Session) -> Friend:
    friend = session.get(Friend, friend_id)
    if friend is None:
        raise HTTPException(status_code=404, detail="Friend not found")
    return friend

@app.get("/friends", response_model=list[FriendRead])
def list_friends(session: Session = Depends(get_session)):
    return session.exec(select(Friend)).all()

@app.get("/friends/{friend_id}", response_model=FriendRead)
def get_friend(friend_id: int, session: Session = Depends(get_session)):
    return get_friend_or_404(friend_id, session)

@app.post("/friends", response_model=FriendRead, status_code=201)
def create_friend(data: FriendCreate, session: Session = Depends(get_session)):
    friend = Friend.model_validate(data)
    session.add(friend)
    session.commit()
    session.refresh(friend)
    return friend

@app.delete("/friends/{friend_id}", status_code=204)
def delete_friend(friend_id: int, session: Session = Depends(get_session)):
    friend = get_friend_or_404(friend_id, session)
    session.delete(friend)
    session.commit()

@app.post("/friends/{friend_id}/notes", response_model=Note, status_code=201)
def add_note(friend_id: int, data: NoteCreate, session: Session = Depends(get_session)):
    get_friend_or_404(friend_id, session)
    note = Note(friend_id=friend_id, text=data.text)
    session.add(note)
    session.commit()
    session.refresh(note)
    return note

@app.post("/friends/{friend_id}/occasions", response_model=Occasion, status_code=201)
def add_occasion(friend_id: int, data: OccasionCreate, session: Session = Depends(get_session)):
    get_friend_or_404(friend_id, session)
    occasion = Occasion(friend_id=friend_id, name=data.name, date=data.date)
    session.add(occasion)
    session.commit()
    session.refresh(occasion)
    return occasion