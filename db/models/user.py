from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Numeric, Column
from decimal import Decimal
from pydantic import EmailStr
from datetime import datetime, UTC, timedelta
from enum import Enum
import uuid

from db import Chapter
from core import get_settings

uuid4 = lambda: str(uuid.uuid4())

access_token_expiration = lambda: (
    datetime.now(UTC) + timedelta(hours=get_settings().access_token_expiration_hours)
)
refresh_token_expiration = lambda: (
    datetime.now(UTC) + timedelta(hours=get_settings().refresh_token_expiration_hours)
)


class TokenEnum(str, Enum):
    ACCESS = "access"
    REFRESH = "refresh"


class User(SQLModel, table=True):
    id: int | None = Field(None, primary_key=True)
    username: str = Field(unique=True, index=True)
    password: str = Field()
    superuser: bool = Field(False)
    email: EmailStr = Field(unique=True)
    balance: Decimal = Field(Decimal("0.00"), sa_column=Column(Numeric(20, 2)))
    tokens: list[Token] = Relationship(back_populates="user")
    bought_chapters: list[BoughtChapter] = Relationship(back_populates="owner")


class Token(SQLModel, table=True):
    id: str = Field(default_factory=uuid4, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    user: User = Relationship(back_populates="tokens")
    expiration: datetime = Field()
    type: TokenEnum


class BoughtChapter(SQLModel, table=True):
    id: str = Field(default_factory=uuid4, primary_key=True)
    file_name: str
    chapter_id: int = Field(foreign_key="chapter.id")
    owner_id: int = Field(foreign_key="user.id")
    chapter: Chapter = Relationship()
    owner: User = Relationship(back_populates="bought_chapters")