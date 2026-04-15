from datetime import datetime, UTC

def is_expired(date: datetime):
    return date < datetime.now(UTC)