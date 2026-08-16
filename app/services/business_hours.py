from datetime import datetime
from zoneinfo import ZoneInfo

from app.core.config import settings


def is_within_business_hours(now: datetime | None = None) -> bool:
    """True when the current local time falls within
    [BUSINESS_HOURS_START_HOUR, BUSINESS_HOURS_END_HOUR).

    e.g. start=10, end=19 means the bot responds from 10:00:00 up to
    (but not including) 19:00:00 local time.
    """
    local_now = (now or datetime.now(ZoneInfo("UTC"))).astimezone(
        ZoneInfo(settings.BUSINESS_HOURS_TIMEZONE)
    )
    return settings.BUSINESS_HOURS_START_HOUR <= local_now.hour < settings.BUSINESS_HOURS_END_HOUR
