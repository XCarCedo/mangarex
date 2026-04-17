from datetime import datetime, UTC


def is_expired(date: datetime):
    date = date.replace(tzinfo=UTC)
    return date < datetime.now(UTC)
