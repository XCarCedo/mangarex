from fastapi import APIRouter, Depends, Query, Form, UploadFile, File, Request, HTTPException, status
from sqlmodel import select
from typing import Annotated
from decimal import Decimal
from uuid import uuid4

import aiofiles
import mimetypes

from dependencies import SuperUserDep, SessionDep, get_current_superuser
from db import User, Comic, Translation, Chapter
from db.models.comic import ComicEnum
from core import constants as cs, paging, get_or_404, get_or_404_pk, asave
from schemas.admin import UserOut, UserIn, TranslationIn, ComicUpdate, TranslationUpdate, ChapterUpdate

router = APIRouter(prefix="/admin", dependencies=[Depends(get_current_superuser)], tags=["admin"])

################ User related admin endpoints ################

@router.get("/users", response_model=list[UserOut])
async def get_users(session: SessionDep, query: str | None = Query(None), page: int = Query(0)):
    # Select only required columns
    qs = select(User.id, User.username, User.email, User.balance, User.superuser)

    # Query the usernames by `query` if it exists
    if query:
        query = f"%{query}%"
        qs = qs.where(User.username.ilike(query))
    
    # Paging
    qs = paging(qs, page, cs.ADMIN_MAXIMUM_USER_QUERY)
    
    return session.exec(qs).all()

@router.get("/users/{username}", response_model=UserOut)
async def get_user(session: SessionDep, username: str):
    return get_or_404(User, session, User.username, username)

@router.put("/users/{username}", response_model=UserOut)
@router.patch("/users/{username}", response_model=UserOut)
async def update_user(username: str, session: SessionDep, body: UserIn):
    user = get_or_404(User, session, User.username, username)
    user.sqlmodel_update(body.model_dump(exclude_unset=True))
    
    session.add(user)
    session.commit()
    session.refresh(user)

    return user

################ Comic related admin endpoints ################

### Create endpoints

@router.post("/comic")
async def create_comic(
        session: SessionDep,
        name: str = Form(),
        type: ComicEnum = Form(),
        cost: Decimal = Form(),
        cover: UploadFile = File()
    ):
    # Make sure file is a valid image
    file_type = mimetypes.guess_file_type(cover.filename)[0]
    if file_type is None or file_type.split("/")[0] != "image":
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Only images are allowed as cover files")

    # Make sure file is less than 10MB
    if cover.size/1024/1024 > cs.MAXIMUM_COVER_SIZE_MB:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Cover image exceeded allowed size (10MB)")

    cover_ext = cover.filename.rsplit(".", 1)[1]
    cover_filename = f"{uuid4()}.{cover_ext}"
    
    await asave(cover, f"static/covers/{cover_filename}")
            
    comic = Comic(name=name, type=type, cost=cost, cover=cover_filename)
    session.add(comic)
    session.commit()
    session.refresh(comic)
    
    return comic

@router.post("/comic/{comic_id}/translation")
async def create_translation(session: SessionDep, comic_id: int, body: TranslationIn):
    ts = Translation(lang=body.lang, comic_id=comic_id)
    session.add(ts)
    session.commit()
    session.refresh(ts)

    return ts

@router.post("/translation/{ts_id}/chapter")
async def create_chapter(session: SessionDep,
        ts_id: int,
        chapter: int = Form(),
        file: UploadFile = File(),
    ):
    if file.filename.rsplit(".", 1)[1] not in ("zip", "rar"):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Only zip/rar are allowed as cover files")

    if file.size/1024/1024 > cs.MAXIMUM_CHAPTER_SIZE_MB:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Cover image exceeded allowed size (10MB)")

    chapter_filename = f"{uuid4()}.{file.filename.rsplit('.', 1)[1]}"
    await asave(file, f"static/chapters/{chapter_filename}")

    chapter_model = Chapter(chapter=chapter, translation_id=ts_id, file=chapter_filename, name=file.filename)

    session.add(chapter_model)
    session.commit()
    session.refresh()

    return chapter_model

### Delete endpoints

@router.delete("/comic/{comic_id}")
async def delete_comic(session: SessionDep, comic_id: int):
    comic = session.get(Comic, comic_id)
    session.delete(comic)
    session.commit()

    return {"ok":True}


@router.delete("/translation/{ts_id}")
async def translation_delete(session: SessionDep, ts_id: int):
    translation = session.get(Translation, ts_id)
    session.delete(translation)
    session.commit()

    return {"ok":True}


@router.delete("/chapter/{chapter_id}")
async def delete_chapter(session: SessionDep, chapter_id: int):
    chapter = session.get(Chapter, chapter_id)
    session.delete(chapter)
    session.commit()

    return {"ok":True}

### Update endpoints

@router.put("/comic/{comic_id}")
@router.patch("/comic/{comic_id}")
async def update_comic(
        session: SessionDep,
        comic_id: int,
        name: str | None = Form(),
        type: ComicEnum | None = Form(),
        cost: Decimal | None = Form(),
        cover: UploadFile | None = File()
    ):
    requested_comic = get_or_404_pk(Comic, session, comic_id)

    cover_filename = None
    if cover:
        # Make sure file is a valid image
        file_type = mimetypes.guess_file_type(cover.filename)[0]
        if file_type is None or file_type.split("/")[0] != "image":
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Only images are allowed as cover files")

        # Make sure file is less than 10MB
        if cover.size/1024/1024 > cs.MAXIMUM_COVER_SIZE_MB:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Cover image exceeded allowed size (10MB)")

        cover_ext = cover.filename.rsplit(".", 1)[1]
        cover_filename = f"{uuid4()}.{cover_ext}"
        
        await asave(cover, f"static/covers/{cover_filename}")
    
    update_model = ComicUpdate(name=name, type=type, cost=cost, cover=cover_filename)
    requested_comic.sqlmodel_update(update_model.model_dump(exclude_none=True))
    
    session.add(requested_comic)
    session.commit()
    session.refresh(requested_comic)
    
    return requested_comic

@router.put("/translation/{ts_id}")
@router.patch("/translation/{ts_id}")
async def update_translation(
        session: SessionDep,
        ts_id: int,
        body: TranslationUpdate
    ):
    requested_ts = get_or_404_pk(Translation, session, ts_id)

    requested_ts.sqlmodel_update(body.model_dump(exclude_none=True))
    session.add(requested_ts)
    session.commit()
    session.refresh(requested_ts)

    return requested_ts

@router.put("/chapter/{chapter_id}")
@router.patch("/chapter/{chapter_id}")
async def update_chapter(session: SessionDep,
        chapter_id: int,
        chapter: int | None = Form(),
        file: UploadFile | None = File(),
    ):
    requested_chp = get_or_404_pk(Chapter, session, chapter_id)

    generated_filename = None
    uploaded_filename = None
    if file:
        uploaded_filename = file.filename
        if file.filename.rsplit(".", 1)[1] not in ("zip", "rar"):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Only zip/rar are allowed as cover files")

        if file.size/1024/1024 > cs.MAXIMUM_CHAPTER_SIZE_MB:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Cover image exceeded allowed size (10MB)")

        generated_filename = f"{uuid4()}.{file.filename.rsplit('.', 1)[1]}"
        await asave(file, f"static/chapters/{generated_filename}")

    update_model = ChapterUpdate(chapter=chapter, name=uploaded_filename, file=generated_filename)
    requested_chp.sqlmodel_update(update_model.model_dump(exclude_none=True))

    session.add(requested_chp)
    session.commit()
    session.refresh()

    return requested_chp