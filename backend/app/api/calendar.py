"""Calendar page (Fig. 6)."""

from __future__ import annotations

from datetime import date, datetime
from typing import Annotated

from fastapi import APIRouter, Query

from app.api.common import READ_ERRORS
from app.api.deps import Common, Repos, Types
from app.schemas import CalendarDayOut, CalendarMonthOut, CalendarYearOut
from app.services import calendar as cal

router = APIRouter(prefix="/calendar", tags=["calendar"])


@router.get("/day", response_model=CalendarDayOut, responses=READ_ERRORS)
def calendar_day(
    repos: Repos,
    scope: Common,
    types: Types,
    date_: Annotated[date | None, Query(alias="date", description="Local date; defaults to today in tz.")] = None,
):
    """Everything for the day panel: 24 h timeline, toy decisions, per-type totals, session list."""
    day = date_ or datetime.now(scope.tz).date()
    return cal.day_panel(repos, types, scope.pet.pet_id, day, scope.tz, scope.type_ids)


@router.get("/month", response_model=CalendarMonthOut, responses=READ_ERRORS)
def calendar_month(
    repos: Repos,
    scope: Common,
    types: Types,
    month: Annotated[str | None, Query(pattern=r"^\d{4}-(0[1-9]|1[0-2])$", examples=["2026-11"],
                                       description="YYYY-MM; defaults to the current month in tz.")] = None,
):
    """One tile per local day: active seconds and session counts per activity type."""
    if month:
        year, mon = (int(p) for p in month.split("-"))
    else:
        now = datetime.now(scope.tz)
        year, mon = now.year, now.month
    return cal.month_view(repos, types, scope.pet.pet_id, year, mon, scope.tz, scope.type_ids)


@router.get("/year", response_model=CalendarYearOut, responses=READ_ERRORS)
def calendar_year(
    repos: Repos,
    scope: Common,
    types: Types,
    year: Annotated[int | None, Query(ge=2000, le=2100, description="Defaults to the current year in tz.")] = None,
):
    """Per-month totals for the Year mode."""
    return cal.year_view(repos, types, scope.pet.pet_id, year or datetime.now(scope.tz).year,
                         scope.tz, scope.type_ids)
