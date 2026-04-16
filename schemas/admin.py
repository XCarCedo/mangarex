from sqlmodel import SQLModel
from decimal import Decimal

class UserOut(SQLModel):
    id: int
    username: str
    email: str
    balance: Decimal
    superuser: bool