from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi_offline import FastAPIOffline
from sqlmodel import SQLModel
from contextlib import asynccontextmanager
import uvicorn
import os

from routers import auth, admin, comic


@asynccontextmanager
async def lifespan(app: FastAPI):
    covers_path = os.path.join("static", "covers")
    chapters_path = os.path.join("static", "chapters")

    os.makedirs(covers_path, exist_ok=True)
    os.makedirs(chapters_path, exist_ok=True)
    yield


app = FastAPIOffline(lifespan=lifespan)

app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(auth.router)
app.include_router(comic.router)
app.include_router(admin.router)

if __name__ == "__main__":
    uvicorn.run(app, port=80)
