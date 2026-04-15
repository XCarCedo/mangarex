from fastapi import APIRouter, status, Depends, HTTPException, Body
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from typing import Annotated
from sqlmodel import select

from schemas.auth import SignUpScheme, SignUpOutScheme, TokenScheme, TokenPair
from dependencies import SessionDep
from core import create_hash, verify_password, is_expired
from db import User, Token, access_token_expiration, refresh_token_expiration, TokenEnum
from collections import namedtuple

router = APIRouter(prefix="/auth")

oauth2_scheme = OAuth2PasswordBearer("auth/login")
TokenDep = Annotated[str, Depends(oauth2_scheme)]

async def get_token_pairs(session: SessionDep, user: User) -> TokenPair:
    access_token = Token(user_id=user.id, expiration=access_token_expiration(), type=TokenEnum.ACCESS)
    refresh_token = Token(user_id=user.id, expiration=refresh_token_expiration(), type=TokenEnum.REFRESH)

    session.add(access_token)
    session.add(refresh_token)
    session.commit()
    session.refresh(access_token)
    session.refresh(refresh_token)

    return TokenPair(access_token.id, refresh_token.id)

@router.post("/signup", response_model=SignUpOutScheme)
async def signup(body: SignUpScheme, session: SessionDep):
    username_check = session.exec(select(User).where(User.username == body.username)).first()
    if username_check:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "This username is already occupied")
    
    email_check = session.exec(select(User).where(User.email == body.email)).first()
    if email_check:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "This email is already occupied")
    
    user_info = body.model_dump()
    user_info["password"] = create_hash(user_info["password"])

    try:
        new_user = User.model_validate(user_info)
        session.add(new_user)
        session.commit()
        session.refresh(new_user)
        
        return new_user
    except Exception as ex:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, f"error: {ex}")

@router.post("/login")
async def login(body: Annotated[OAuth2PasswordRequestForm, Depends()], session: SessionDep):
    try:
        user = session.exec(select(User).where(User.username==body.username)).first()
        if not user:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid username/password")
        if not verify_password(body.password, user.password):
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid username/password")
        
        token_pair = await get_token_pairs(session, user)

        return TokenScheme(access_token=token_pair.access_token, refresh_token=token_pair.refresh_token, token_type="bearer")
    except Exception as ex:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, {"details":f"error: {ex}"})

@router.post("/refresh")
async def refresh(refresh_token: Annotated[str, Body(embed=True)], session: SessionDep):
    token = session.get(Token, refresh_token)
    if token is None or token.type != TokenEnum.REFRESH or is_expired(token.expiration):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, {"details":"Invalid refresh token"})
    
    token_pair = await get_token_pairs(session, token.user)
    session.delete(token)
    session.commit()

    return TokenScheme(access_token=token_pair.access_token, refresh_token=token_pair.refresh_token, token_type="bearer")
