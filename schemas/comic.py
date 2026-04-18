from sqlmodel import SQLModel
from decimal import Decimal

from db import Chapter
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
    type: ComicEnum
    cover: str
    cost: Decimal
    translations: list[TranslationOut]

class ChapterOut(SQLModel):
    id: int
    name: str
    chapter: int