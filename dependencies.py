from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session
from sqlalchemy.orm import joinedload
from typing import Annotated
from sqlmodel import select

from db import engine, Token, TokenEnum, User
from core import is_expired

oauth2_scheme = OAuth2PasswordBearer("auth/login")
TokenDep = Annotated[str, Depends(oauth2_scheme)]


async def get_session():
    with Session(engine) as session:
        yield session


async def get_current_user(token: TokenDep, session: SessionDep):
    db_token = session.exec(
        select(Token).where(Token.id == token).options(joinedload(Token.user))
    ).first()

    if (
        not db_token
        or db_token.type != TokenEnum.ACCESS
        or is_expired(db_token.expiration)
    ):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid token")

    return db_token.user


async def get_current_superuser(user: UserDep):
    if not user.superuser:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Only superusers/admins are allowed to access this endpoint",
        )

    return user


SessionDep = Annotated[Session, Depends(get_session)]
UserDep = Annotated[User, Depends(get_current_user)]
SuperUserDep = Annotated[User, Depends(get_current_superuser)]
