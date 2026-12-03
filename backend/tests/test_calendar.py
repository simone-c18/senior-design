from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pytest

from app.db.mock.repositories import MockDecisionRepo, MockSessionRepo
from app.db.repositories.base import Session
from app.services import calendar as cal
from app.services.presenters import TypeLookup
from app.services.timeutil import day_bounds
from tests.conftest import assert_error

API = "/api/v1"
NY = ZoneInfo("America/New_York")
UTC = timezone.utc


def _s(sid, type_id, start, end, pet_id=1):
    return Session(sid, pet_id, type_id, start, end, int((end - start).total_seconds()), 0.9, None, "test")


@pytest.fixture
def small(repos):
    """Hand-built sessions around a midnight and the 2026-11-01 DST change."""
    local = lambda y, m, d, h, mi=0: datetime(y, m, d, h, mi, tzinfo=NY).astimezone(UTC)
    sessions = [
        _s(1, 2, local(2026, 11, 9, 23, 0), local(2026, 11, 10, 6, 0)),     # nap across midnight
        _s(2, 1, local(2026, 11, 10, 7, 0), local(2026, 11, 10, 7, 10)),    # meal
        _s(3, 3, local(2026, 11, 10, 23, 50), local(2026, 11, 11, 0, 20)),  # play across midnight
        _s(4, 1, local(2026, 11, 1, 12, 0), local(2026, 11, 1, 12, 5)),     # on the 25 h DST day
    ]
    repos.sessions = MockSessionRepo(sessions)
    repos.decisions = MockDecisionRepo([])
    return repos


def test_day_clips_but_lists_whole_sessions(small):
    types = TypeLookup.load(small.activity_types)
    out = cal.day_panel(small, types, 1, date(2026, 11, 10), NY, None)
    totals = {t.activity_type.key: (t.total_s, t.count) for t in out.totals}
    assert totals["resting"] == (6 * 3600, 0)      # 00:00-06:00 only; started the day before
    assert totals["eating_drinking"] == (600, 1)
    assert totals["playing"] == (600, 1)           # 23:50-24:00
    assert out.active_s == 1200                    # resting is not "active"
    assert [t.session_id for t in out.timeline] == [1, 2, 3]
    assert out.timeline[0].clipped and not out.timeline[1].clipped and out.timeline[2].clipped
    whole = {s.session_id: s.duration_s for s in out.sessions}
    assert whole[1] == 7 * 3600 and whole[3] == 1800


def test_dst_day_is_25_hours(small):
    lo, hi = day_bounds(date(2026, 11, 1), NY)
    assert hi - lo == timedelta(hours=25)
    types = TypeLookup.load(small.activity_types)
    tile = next(t for t in cal.month_view(small, types, 1, 2026, 11, NY, None).days if t.date == date(2026, 11, 1))
    assert tile.counts == {"eating_drinking": 1} and tile.active_s == 300


def test_month_tiles_split_across_midnight(small):
    types = TypeLookup.load(small.activity_types)
    days = {t.date: t for t in cal.month_view(small, types, 1, 2026, 11, NY, None).days}
    assert len(days) == 30
    assert days[date(2026, 11, 10)].active_s == 1200
    assert days[date(2026, 11, 11)].active_s == 1200  # the 20 play minutes after midnight
    assert days[date(2026, 11, 9)].counts == {"resting": 1}


def test_month_matches_day_panels_on_seed_data(client):
    month = client.get(f"{API}/calendar/month", params={"month": "2026-11", "tz": "America/New_York"}).json()
    for tile in month["days"][::7]:
        day = client.get(f"{API}/calendar/day", params={"date": tile["date"], "tz": "America/New_York"}).json()
        assert day["active_s"] == tile["active_s"]
        assert {t["activity_type"]["key"]: t["count"] for t in day["totals"] if t["count"]} == tile["counts"]


def test_year_sums_months(client):
    year = client.get(f"{API}/calendar/year", params={"year": 2026}).json()
    nov = next(m for m in year["months"] if m["month"] == "2026-11")
    month = client.get(f"{API}/calendar/month", params={"month": "2026-11"}).json()
    assert nov["active_s"] == sum(d["active_s"] for d in month["days"])
    assert nov["days_with_data"] == 30
    assert next(m for m in year["months"] if m["month"] == "2026-01")["days_with_data"] == 0


def test_day_panel_includes_toy_decisions(client):
    day = client.get(f"{API}/calendar/day", params={"date": "2026-11-20"}).json()
    assert day["toy_decisions"]
    assert all(day["day_start"] <= d["ts"] < day["day_end"] for d in day["toy_decisions"])


def test_calendar_param_validation(client):
    assert_error(client.get(f"{API}/calendar/month", params={"month": "2026-13"}), 422)
    assert_error(client.get(f"{API}/calendar/day", params={"date": "2026-02-30"}), 422)
    assert_error(client.get(f"{API}/calendar/year", params={"year": 1900}), 422)
