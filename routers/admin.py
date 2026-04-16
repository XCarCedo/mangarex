from fastapi import APIRouter, Depends, Query, Form, UploadFile, File, Request
from sqlmodel import select
from typing import Annotated
from decimal import Decimal
from uuid import uuid4

import aiofiles

from dependencies import SuperUserDep, SessionDep, get_current_superuser
from db import User, Comic, Translation, Chapter
from db.models.comic import ComicEnum
from core import constants as cs, paging, get_or_404
from schemas.admin import UserOut, UserIn

router = APIRouter(prefix="/admin", dependencies=[Depends(get_current_superuser)], tags=["admin"])

################ User related admin endpoints ################

@router.get("/users", response_model=list[UserOut])
async def get_users(session: SessionDep, query: str | None = Query(None), page: int = Query(0)):
    # Select only required columns
    qs = select(User.id, User.username, User.email, User.balance, User.superuser)

    # Query the usernames by `query` if it exists
    if query:
        query = f"%{query}%"
        qs = qs.where(User.username.ilike(query))
    
    # Paging
    qs = paging(qs, page, cs.ADMIN_MAXIMUM_USER_QUERY)
    
    return session.exec(qs).all()

@router.get("/users/{username}", response_model=UserOut)
async def get_user(session: SessionDep, username: str):
    return get_or_404(User, session, User.username, username)

@router.put("/users/{username}", response_model=UserOut)
@router.patch("/users/{username}", response_model=UserOut)
async def update_user(username: str, session: SessionDep, body: UserIn):
    user = get_or_404(User, session, User.username, username)
    user.sqlmodel_update(body.model_dump(exclude_unset=True))
    
    session.add(user)
    session.commit()
    session.refresh(user)

    return user

################ Comic related admin endpoints ################

@router.post("/comic")
async def create_comic(
        session: SessionDep,
        name: str = Form(),
        type: ComicEnum = Form(),
        cost: Decimal = Form(),
        cover: UploadFile = File()
    ):
    cover_filename = f"{uuid4()}.{cover.filename.rsplit(".", 1)[1]}"
    async with aiofiles.open(f"static/{cover_filename}", "wb") as static_file:
        while True:
            chunk = await cover.read(1024*1024)
            if not chunk:
                break
            
            await static_file.write(chunk)
            
    comic = Comic(name=name, type=type, cost=cost, cover=cover_filename)
    session.add(comic)
    session.commit()
    session.refresh(comic)
    
    return comic
