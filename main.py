from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi_offline import FastAPIOffline
from sqlmodel import SQLModel
from contextlib import asynccontextmanager

from routers import auth, admin, comic
from db import engine

@asynccontextmanager
async def lifespan(app: FastAPI):
    # SQLModel.metadata.create_all(engine)
    yield

app = FastAPIOffline(lifespan=lifespan)

app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(auth.router)
app.include_router(comic.router)
app.include_router(admin.router)
