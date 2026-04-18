from sqlmodel import SQLModel
from decimal import Decimal

from db import Translation
from db.models.comic import ComicEnum


class ComicOut(SQLModel):
    id: int
    name: str
    type: str
    cover: str
    cost: Decimal
    translations: list[Translation]
