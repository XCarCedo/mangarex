from sqlmodel import SQLModel
from decimal import Decimal

from db.models.comic import LangEnum, ComicEnum


class UserOut(SQLModel):
    id: int
    username: str
    email: str
    balance: Decimal
    superuser: bool


class UserIn(SQLModel):
    username: str | None = None
    email: str | None = None
    balance: Decimal | None = None
    superuser: bool | None = None


class TranslationIn(SQLModel):
    lang: LangEnum


class TranslationUpdate(SQLModel):
    lang: LangEnum | None


class ComicUpdate(SQLModel):
    name: str | None
    type: ComicEnum | None
    cost: Decimal | None
    cover: str | None


class ChapterUpdate(SQLModel):
    chapter: int | None
    name: str | None
    file: str | None
