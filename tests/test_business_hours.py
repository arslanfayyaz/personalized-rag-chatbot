from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from app.services.business_hours import is_within_business_hours

TZ = ZoneInfo("America/New_York")


@pytest.mark.parametrize(
    "hour,minute,expected",
    [
        (0, 0, False),
        (9, 59, False),
        (10, 0, True),  # start hour is inclusive
        (13, 30, True),
        (18, 59, True),
        (19, 0, False),  # end hour is exclusive
        (23, 0, False),
    ],
)
def test_is_within_business_hours_boundaries(hour, minute, expected):
    dt = datetime(2026, 8, 16, hour, minute, tzinfo=TZ)
    assert is_within_business_hours(dt) is expected


def test_is_within_business_hours_converts_other_timezones():
    # 09:00 UTC is 05:00 America/New_York (EDT, UTC-4) -> outside business hours
    dt = datetime(2026, 8, 16, 9, 0, tzinfo=ZoneInfo("UTC"))
    assert is_within_business_hours(dt) is False

    # 15:00 UTC is 11:00 America/New_York -> inside business hours
    dt = datetime(2026, 8, 16, 15, 0, tzinfo=ZoneInfo("UTC"))
    assert is_within_business_hours(dt) is True
