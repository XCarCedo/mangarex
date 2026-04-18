from fastapi import APIRouter, Form, UploadFile, File, HTTPException, status
from sqlmodel import select
from decimal import Decimal
from uuid import uuid4

import mimetypes

from dependencies import SessionDep
from db import Comic, Translation, Chapter
from db.models.comic import ComicEnum
from core import constants as cs, get_or_404_pk, asave
from schemas.admin import TranslationIn, ComicUpdate, TranslationUpdate, ChapterUpdate

router = APIRouter()


@router.post("/comic")
async def create_comic(
    session: SessionDep,
    name: str = Form(),
    type: ComicEnum = Form(),
    cost: Decimal = Form(),
    cover: UploadFile = File(),
):
    # Make sure this name is not already occupied
    name_check = session.exec(select(Comic).where(Comic.name == name)).first()
    if name_check:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, "This name is already occupied"
        )

    # Make sure file is a valid image
    file_type = mimetypes.guess_file_type(cover.filename)[0]
    if file_type is None or file_type.split("/")[0] != "image":
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, "Only images are allowed as cover files"
        )

    # Make sure file is less than 10MB
    if cover.size / 1024 / 1024 > cs.MAXIMUM_COVER_SIZE_MB:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, f"Cover image exceeded allowed size ({cs.MAXIMUM_COVER_SIZE_MB}MB)"
        )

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
async def create_chapter(
    session: SessionDep,
    ts_id: int,
    chapter: int = Form(),
    file: UploadFile = File(),
):
    # Check if there's an Translation model with id of ts_id
    get_or_404_pk(Translation, session, ts_id)

    # Check if there's already a chapter with this chapter num for this translation
    duplicate_check = session.exec(select(Chapter).where(Chapter.translation_id==ts_id).where(Chapter.chapter==chapter)).first()
    if duplicate_check:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"There is already an existing chapter {str(chapter)!r} for this translation")

    if file.filename.rsplit(".", 1)[1] not in ("zip", "rar"):
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, "Only zip/rar are allowed as cover files"
        )

    if file.size / 1024 / 1024 > cs.MAXIMUM_CHAPTER_SIZE_MB:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, f"Cover image exceeded allowed size ({cs.MAXIMUM_CHAPTER_SIZE_MB}MB)"
        )

    chapter_filename = f"{uuid4()}.{file.filename.rsplit('.', 1)[1]}"
    await asave(file, f"static_private/chapters/{chapter_filename}")

    chapter_model = Chapter(
        chapter=chapter, translation_id=ts_id, file=chapter_filename, name=file.filename
    )

    session.add(chapter_model)
    session.commit()
    session.refresh(chapter_model)

    return chapter_model


### Delete endpoints


@router.delete("/comic/{comic_id}")
async def delete_comic(session: SessionDep, comic_id: int):
    comic = get_or_404_pk(Comic, session, comic_id)
    session.delete(comic)
    session.commit()

    return {"ok": True}


@router.delete("/translation/{ts_id}")
async def translation_delete(session: SessionDep, ts_id: int):
    translation = get_or_404_pk(Translation, session, ts_id)
    session.delete(translation)
    session.commit()

    return {"ok": True}


@router.delete("/chapter/{chapter_id}")
async def delete_chapter(session: SessionDep, chapter_id: int):
    chapter = session.get(Chapter, session, chapter_id)
    session.delete(chapter)
    session.commit()

    return {"ok": True}


### Update endpoints


@router.put("/comic/{comic_id}")
async def update_comic(
    session: SessionDep,
    comic_id: int,
    name: str | None = Form(),
    type: ComicEnum | None = Form(),
    cost: Decimal | None = Form(),
    cover: UploadFile | None = File(),
):
    requested_comic = get_or_404_pk(Comic, session, comic_id)

    cover_filename = None
    if cover:
        # Make sure file is a valid image
        file_type = mimetypes.guess_file_type(cover.filename)[0]
        if file_type is None or file_type.split("/")[0] != "image":
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST, "Only images are allowed as cover files"
            )

        # Make sure file is less than 10MB
        if cover.size / 1024 / 1024 > cs.MAXIMUM_COVER_SIZE_MB:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST, "Cover image exceeded allowed size (10MB)"
            )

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
async def update_translation(session: SessionDep, ts_id: int, body: TranslationUpdate):
    requested_ts = get_or_404_pk(Translation, session, ts_id)

    requested_ts.sqlmodel_update(body.model_dump(exclude_none=True))
    session.add(requested_ts)
    session.commit()
    session.refresh(requested_ts)

    return requested_ts


@router.put("/chapter/{chapter_id}")
async def update_chapter(
    session: SessionDep,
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
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST, "Only zip/rar are allowed as cover files"
            )

        if file.size / 1024 / 1024 > cs.MAXIMUM_CHAPTER_SIZE_MB:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST, "Cover image exceeded allowed size (10MB)"
            )

        generated_filename = f"{uuid4()}.{file.filename.rsplit('.', 1)[1]}"
        await asave(file, f"static_private/chapters/{generated_filename}")

    update_model = ChapterUpdate(
        chapter=chapter, name=uploaded_filename, file=generated_filename
    )
    requested_chp.sqlmodel_update(update_model.model_dump(exclude_none=True))

    session.add(requested_chp)
    session.commit()
    session.refresh(requested_chp)

    return requested_chp
