from fastapi import APIRouter, Request, HTTPException, status
from fastapi.responses import FileResponse
from sqlmodel import select

from core import paging, constants as cs, get_url, get_or_404_pk
from db import Comic, Translation, Chapter, BoughtChapter
from db.models.comic import ComicEnum
from dependencies import SessionDep, UserDep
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


@router.get("/comic/{comic_id}", response_model=ComicOut)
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

# Purchase and downloading endpoints

@router.get("/chapter/{chp_id}/buy")
async def buy_chapter(user: UserDep, session: SessionDep, chp_id: int):
    chapter = get_or_404_pk(Chapter, session, chp_id)
    chapter_cost = chapter.translation.comic.cost
    
    duplicate_check = session.exec(
        select(BoughtChapter).where(BoughtChapter.owner_id==user.id).where(BoughtChapter.chapter_id==chp_id)
    ).first()
    if duplicate_check:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "You already own this chapter")
    if user.balance < chapter.translation.comic.cost:
        raise HTTPException(status.HTTP_402_PAYMENT_REQUIRED, "Insufficient balance")
    
    try:
        user.balance -= chapter_cost
        purchase_model = BoughtChapter(file_name=chapter.name, chapter_id=chp_id, owner_id=user.id)
        
        session.add(purchase_model)
        session.add(user)
        session.commit()
    except Exception:
        session.rollback()
        raise

    return {"ok":True}

@router.get("/chapter")
async def get_my_chapters(user: UserDep, session: SessionDep, query: str | None = None, page: int = 0):
    qs = select(BoughtChapter).where(BoughtChapter.owner_id==user.id)
    if query:
        qs = qs.where(BoughtChapter.file_name.ilike(f"%{query}%"))

    qs = paging(qs, page, cs.HOME_PAGE_MAXIMUM_COMIC_QUERY)
    return session.exec(qs).all()


@router.get("/dl/{boughtchapter_id}", response_class=FileResponse)
async def download_chapter(user: UserDep, boughtchapter_id: str, session: SessionDep):
    boughtchapter = get_or_404_pk(BoughtChapter, session, boughtchapter_id)

    if boughtchapter.owner_id != user.id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid id")
    
    return FileResponse(f"static_private/chapters/{boughtchapter.chapter.file}", filename=boughtchapter.file_name)