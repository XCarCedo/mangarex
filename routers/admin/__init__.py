from fastapi import APIRouter, Depends
from dependencies import get_current_superuser

from . import comic
from . import user

router = APIRouter(prefix="/admin", dependencies=[Depends(get_current_superuser)], tags=["admin"])

router.include_router(user.router)
router.include_router(comic.router)