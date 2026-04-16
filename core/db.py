from sqlmodel import select
from fastapi import HTTPException

def paging(qs, page: int, page_size: int):
    return qs.offset(page * page_size).limit(page_size)

def get_or_404(model, session, filter, by):
    qs = session.exec(select(model).where(filter==by)).first()
    if not qs:
        raise HTTPException(404, f"Couldn't find a {model.__name__!r} with `{filter}` of {by!r}")
    
    return qs

def get_or_404_pk(model, session, pk):
    qs = session.get(model, pk)
    if not qs:
        raise HTTPException(404, f"Couldn't find a {model.__name__!r} with primary key of {pk}")
    
    return qs.first()