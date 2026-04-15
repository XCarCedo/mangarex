from fastapi import FastAPI
from sqlmodel import SQLModel
from contextlib import asynccontextmanager

from routers import auth
from db import engine

@asynccontextmanager
async def lifespan(app: FastAPI):
    # SQLModel.metadata.create_all(engine)
    yield

app = FastAPI(lifespan=lifespan)
app.include_router(auth.router)