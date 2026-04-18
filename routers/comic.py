from fastapi import APIRouter, Request
from sqlmodel import select

from core import paging, constants as cs, get_url, get_or_404_pk
from db import Comic, Translation, Chapter
from db.models.comic import ComicEnum
from dependencies import SessionDep
from schemas.comic import ComicOut, TranslationOut, ChapterOut

router = APIRouter(tags=["home"])


@router.get("/", response_model=list[ComicOut])
async def homepage(
    session: SessionDep,
    request: Request,
    page: int = 0,
    query: str | None = None,
    type: ComicEnum | None = None,
):
    qs = select(Comic)
    if query:
        qs = qs.where(Comic.name.ilike(f"%{query}%"))
    if type:
        qs = qs.where(Comic.type == type)

    qs = paging(qs, page, cs.HOME_PAGE_MAXIMUM_COMIC_QUERY)
    result = session.exec(qs).all()

    def set_urls(comic: Comic):
        comic.cover = get_url(request, "covers", comic.cover)
        return comic

    return list(map(set_urls, result))


@router.get("/{comic_id}", response_model=ComicOut)
async def get_comic(session: SessionDep, comic_id: int):
    return get_or_404_pk(Comic, session, comic_id)

@router.get("/translation/{ts_id}", response_model=TranslationOut)
async def get_translation(session: SessionDep, ts_id: int):
    return get_or_404_pk(Translation, session, ts_id)

@router.get("/translation/{ts_id}/chapters", response_model=list[ChapterOut])
async def get_chapters(session: SessionDep, ts_id: int, page: int = 0):
    qs = select(Chapter).where(Chapter.translation_id==ts_id)
    qs = paging(qs, page, cs.HOME_PAGE_MAXIMUM_COMIC_QUERY)
    return session.exec(qs).all()