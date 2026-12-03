"""Trends page (Fig. 3). Contract only: built in phase 3."""

from __future__ import annotations

from typing import Annotated, Literal

from fastapi import APIRouter, Query

from app.api.common import STUB_ERRORS, not_built
from app.api.deps import Common
from app.schemas import AlertOut, ByWeekdayOut, HeatmapOut, SummaryOut, TimeseriesOut

router = APIRouter(tags=["stats"])


@router.get("/stats/summary", response_model=SummaryOut, responses=STUB_ERRORS)
def stats_summary(
    scope: Common,
    range_: Annotated[Literal["today", "week", "month", "year"] | None, Query(alias="range")] = None,
    compare: Annotated[Literal["previous"] | None, Query()] = None,
):
    """Metric cards with change vs the previous period. **Phase 3.**"""
    not_built(3, "GET /stats/summary")


@router.get("/stats/heatmap", response_model=HeatmapOut, responses=STUB_ERRORS)
def stats_heatmap(scope: Common, metric: Annotated[str, Query()] = "active"):
    """7 x 24 grid of average minutes by weekday and local hour. **Phase 3.**"""
    not_built(3, "GET /stats/heatmap")


@router.get("/stats/by-weekday", response_model=ByWeekdayOut, responses=STUB_ERRORS)
def stats_by_weekday(scope: Common):
    """Daily average per weekday per activity type. **Phase 3.**"""
    not_built(3, "GET /stats/by-weekday")


@router.get("/stats/timeseries", response_model=TimeseriesOut, responses=STUB_ERRORS)
def stats_timeseries(scope: Common, bucket: Annotated[Literal["hour", "day", "week", "month"], Query()] = "day"):
    """Totals per bucket per activity type. **Phase 3.**"""
    not_built(3, "GET /stats/timeseries")


@router.get("/insights/alerts", response_model=list[AlertOut], responses=STUB_ERRORS)
def insights_alerts(scope: Common):
    """Alerts when the cat's routine changes. **Phase 3.**"""
    not_built(3, "GET /insights/alerts")
