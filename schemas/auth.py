from sqlmodel import SQLModel, Field
from pydantic import EmailStr
from dataclasses import dataclass
from decimal import Decimal


class SignUpScheme(SQLModel):
    username: str = Field(min_length=4, max_length=50)
    password: str = Field(min_length=4, max_length=100)
    email: EmailStr = Field(max_length=100)


class SignUpOutScheme(SQLModel):
    username: str
    email: str
    balance: Decimal


class TokenScheme(SQLModel):
    access_token: str
    refresh_token: str
    token_type: str


@dataclass(frozen=True)
class TokenPair:
    access_token: str
    refresh_token: str
