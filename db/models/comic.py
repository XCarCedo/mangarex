from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Numeric, Column, UniqueConstraint
from decimal import Decimal
from enum import Enum

class ComicEnum(str, Enum):
    MANGA = "manga"
    MANHWA = "manhwa"
    MANHUA = "manhua"
    COMIC = "comic"

class LangEnum(str, Enum):
    FA = "fa"
    ENG = "eng"
    JP = "jp"

class Comic(SQLModel, table=True):
    id: int = Field(primary_key=True)
    name: str = Field(index=True, unique=True)
    translations: list[Translation] = Relationship(back_populates="comic")
    type: ComicEnum
    cost: Decimal = Field(sa_column=Column(Numeric(20, 2)))
    cover: str | None = Field(None)

class Translation(SQLModel, table=True):
    id: int = Field(primary_key=True)
    lang: LangEnum
    comic_id: int = Field(foreign_key="comic.id")
    comic: Comic = Relationship(back_populates="translations")
    chapters: list[Chapter] = Relationship(back_populates="translation")

class Chapter(SQLModel, table=True):
    __table_args__ = (
        UniqueConstraint("chapter", "translation_id"),
    )
    id: int = Field(primary_key=True)
    chapter: int
    file: str
    name: str
    translation_id: int = Field(foreign_key="translation.id")
    translation: Translation = Relationship(back_populates="chapters")