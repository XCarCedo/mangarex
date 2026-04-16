from fastapi import APIRouter, Depends, Query
from sqlmodel import select
from typing import Annotated

from dependencies import SuperUserDep, SessionDep, get_current_superuser
from db import User, Comic, Translation, Chapter
from core import constants as cs, paging, get_or_404
from schemas.admin import UserOut, UserIn

router = APIRouter(prefix="/admin", dependencies=[Depends(get_current_superuser)], tags=["admin"])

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
