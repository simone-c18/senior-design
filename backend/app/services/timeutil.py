"""Time zone helpers. Data is stored in UTC; days are in the user's local time.

Daylight-saving days are 23 or 25 hours long.
"""

from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.errors import validation

UTC = timezone.utc


def resolve_tz(name: str) -> ZoneInfo:
    try:
        return ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError):
        raise validation("invalid_timezone", f"Unknown IANA time zone {name!r}", {"tz": name})


def is_valid_tz(name: str) -> bool:
    try:
        ZoneInfo(name)
        return True
    except (ZoneInfoNotFoundError, ValueError):
        return False


def ensure_utc(dt: datetime) -> datetime:
    """Times with no time zone are treated as UTC."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


def local_midnight(day: date, tz: ZoneInfo) -> datetime:
    return datetime.combine(day, time.min, tzinfo=tz).astimezone(UTC)


def day_bounds(day: date, tz: ZoneInfo) -> tuple[datetime, datetime]:
    return local_midnight(day, tz), local_midnight(day + timedelta(days=1), tz)


def month_days(year: int, month: int) -> list[date]:
    first = date(year, month, 1)
    nxt = date(year + (month == 12), month % 12 + 1, 1)
    return [first + timedelta(days=i) for i in range((nxt - first).days)]


def overlap_s(start: datetime, end: datetime, lo: datetime, hi: datetime) -> int:
    """Seconds of [start, end) that fall inside [lo, hi)."""
    s, e = max(start, lo), min(end, hi)
    return max(0, int((e - s).total_seconds()))


def local_date(dt: datetime, tz: ZoneInfo) -> date:
    return dt.astimezone(tz).date()
