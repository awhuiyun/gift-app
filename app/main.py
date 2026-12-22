from contextlib import asynccontextmanager

from fastapi import FastAPI

from .db import create_tables
from .routers import friends


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield


app = FastAPI(title="Gift helper", lifespan=lifespan)

app.include_router(friends.router)
