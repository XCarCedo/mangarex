
def paging(qs, page: int, page_size: int):
    return qs.offset(page * page_size).limit(page_size)