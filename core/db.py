from sqlmodel import select
from fastapi import HTTPException
from typing import TypeVar, Type

Model = TypeVar("model")
QuerySet = TypeVar("queryset")


def paging(qs: QuerySet, page: int, page_size: int) -> QuerySet:
    return qs.offset(page * page_size).limit(page_size)


def get_or_404(model: Type[Model], session, filter, by) -> Model:
    qs = session.exec(select(model).where(filter == by)).first()
    if not qs:
        raise HTTPException(
            404, f"Couldn't find a {model.__name__!r} with `{filter}` of {by!r}"
        )

    return qs


def get_or_404_pk(model: Type[Model], session, pk) -> Model:
    qs = session.get(model, pk)
    if not qs:
        raise HTTPException(
            404, f"Couldn't find a {model.__name__!r} with primary key of {pk}"
        )

    return qs.first()
