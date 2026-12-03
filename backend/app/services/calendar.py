"""Calendar day, month and year views (Fig. 6).

A session that crosses midnight is split between the days for totals, but
listed whole in the day's session list.
"""

from __future__ import annotations

from bisect import bisect_right
from collections import defaultdict
from datetime import date, timedelta
from typing import Sequence
from zoneinfo import ZoneInfo

from app.db.repositories.base import Repositories, Session
from app.schemas import (
    CalendarDayOut,
    CalendarDayTile,
    CalendarMonthOut,
    CalendarYearMonth,
    CalendarYearOut,
    DayToyDecision,
    TimelineItem,
    TypeTotal,
)
from app.services.presenters import TypeLookup, session_out
from app.services.timeutil import day_bounds, local_midnight, month_days, overlap_s

# Activity types that don't count as "active time". Uses keys, not ids,
# because ids can change when the model is retrained.
REST_TYPE_KEYS = frozenset({"resting"})


def _is_active(type_id: int, types: TypeLookup) -> bool:
    return types.key(type_id) not in REST_TYPE_KEYS


def day_panel(
    repos: Repositories,
    types: TypeLookup,
    pet_id: int,
    day: date,
    tz: ZoneInfo,
    type_ids: Sequence[int] | None,
) -> CalendarDayOut:
    lo, hi = day_bounds(day, tz)
    sessions = repos.sessions.list_overlapping(pet_id, lo, hi, type_ids)

    totals_s: dict[int, int] = defaultdict(int)
    counts: dict[int, int] = defaultdict(int)
    timeline: list[TimelineItem] = []
    active_s = 0
    for s in sessions:
        secs = overlap_s(s.start_ts, s.end_ts, lo, hi)
        totals_s[s.type_id] += secs
        if lo <= s.start_ts < hi:
            counts[s.type_id] += 1
        if _is_active(s.type_id, types):
            active_s += secs
        timeline.append(
            TimelineItem(
                session_id=s.session_id,
                activity_type=types.out(s.type_id),
                start_ts=max(s.start_ts, lo),
                end_ts=min(s.end_ts, hi),
                clipped=s.start_ts < lo or s.end_ts > hi,
            )
        )

    shown_types = list(type_ids) if type_ids else [t.id for t in repos.activity_types.list_enabled()]
    for tid in totals_s:
        if tid not in shown_types:
            shown_types.append(tid)

    decisions = repos.decisions.list_range(pet_id, lo, hi)
    return CalendarDayOut(
        date=day,
        tz=tz.key,
        day_start=lo,
        day_end=hi,
        active_s=active_s,
        timeline=timeline,
        toy_decisions=[
            DayToyDecision(
                decision_id=d.decision_id,
                ts=d.ts,
                decision=d.decision,
                reason_text=d.reason_text,
                result=d.outcome.result if d.outcome else None,
            )
            for d in decisions
        ],
        totals=[
            TypeTotal(activity_type=types.out(tid), total_s=totals_s.get(tid, 0), count=counts.get(tid, 0))
            for tid in sorted(shown_types)
        ],
        sessions=[session_out(s, types) for s in sessions],
    )


def _tiles(
    sessions: list[Session], days: list[date], tz: ZoneInfo, types: TypeLookup
) -> list[CalendarDayTile]:
    """Active seconds and session counts for each local day."""
    bounds = [local_midnight(d, tz) for d in days] + [local_midnight(days[-1] + timedelta(days=1), tz)]
    active = [0] * len(days)
    counts: list[dict[str, int]] = [defaultdict(int) for _ in days]

    for s in sessions:
        # Day the session starts in (or the first day, if earlier).
        first = max(0, bisect_right(bounds, s.start_ts) - 1)
        if bounds[0] <= s.start_ts < bounds[-1]:
            counts[first][types.key(s.type_id)] += 1
        if not _is_active(s.type_id, types):
            continue
        i = first
        while i < len(days) and bounds[i] < s.end_ts:
            active[i] += overlap_s(s.start_ts, s.end_ts, bounds[i], bounds[i + 1])
            i += 1

    return [
        CalendarDayTile(date=d, active_s=active[i], counts=dict(counts[i]))
        for i, d in enumerate(days)
    ]


def month_view(
    repos: Repositories,
    types: TypeLookup,
    pet_id: int,
    year: int,
    month: int,
    tz: ZoneInfo,
    type_ids: Sequence[int] | None,
) -> CalendarMonthOut:
    days = month_days(year, month)
    lo = local_midnight(days[0], tz)
    hi = local_midnight(days[-1] + timedelta(days=1), tz)
    sessions = repos.sessions.list_overlapping(pet_id, lo, hi, type_ids)
    return CalendarMonthOut(month=f"{year:04d}-{month:02d}", tz=tz.key, days=_tiles(sessions, days, tz, types))


def year_view(
    repos: Repositories,
    types: TypeLookup,
    pet_id: int,
    year: int,
    tz: ZoneInfo,
    type_ids: Sequence[int] | None,
) -> CalendarYearOut:
    months: list[CalendarYearMonth] = []
    for m in range(1, 13):
        tiles = month_view(repos, types, pet_id, year, m, tz, type_ids).days
        counts: dict[str, int] = defaultdict(int)
        for tile in tiles:
            for key, n in tile.counts.items():
                counts[key] += n
        months.append(
            CalendarYearMonth(
                month=f"{year:04d}-{m:02d}",
                active_s=sum(t.active_s for t in tiles),
                counts=dict(counts),
                days_with_data=sum(1 for t in tiles if t.active_s or t.counts),
            )
        )
    return CalendarYearOut(year=year, tz=tz.key, months=months)
