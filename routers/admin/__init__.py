from fastapi import APIRouter, Depends
from dependencies import get_current_superuser

from . import comic_admin
from . import user_admin

router = APIRouter(
    prefix="/admin", dependencies=[Depends(get_current_superuser)], tags=["admin"]
)

router.include_router(user_admin.router)
router.include_router(comic_admin.router)
