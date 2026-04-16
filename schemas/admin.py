from sqlmodel import SQLModel
from decimal import Decimal

from db.models.comic import LangEnum

class UserOut(SQLModel):
    id: int
    username: str
    email: str
    balance: Decimal
    superuser: bool

class UserIn(SQLModel):
    username: str | None
    email: str | None
    balance: Decimal | None
    superuser: bool | None

class TranslationIn(SQLModel):
    lang: LangEnum
