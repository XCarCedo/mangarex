from sqlmodel import SQLModel
from decimal import Decimal

from db import Translation, Chapter
from db.models.comic import ComicEnum, LangEnum


class TranslationOutNested(SQLModel):
    id: int
    lang: LangEnum
    chapters: list[Chapter]


class TranslationOut(SQLModel):
    id: int
    lang: LangEnum


class ComicOut(SQLModel):
    id: int
    name: str
    type: str
    cover: str
    cost: Decimal
    translations: list[TranslationOut]
