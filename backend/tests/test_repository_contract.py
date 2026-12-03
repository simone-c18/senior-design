"""Rules every repository implementation must pass.

Add the SQLite implementation to IMPLEMENTATIONS once it exists.
"""

from datetime import datetime, timedelta, timezone

import pytest

from app.db.repositories.base import Repositories
from tests.conftest import NOW

UTC = timezone.utc


@pytest.fixture(params=["mock"])
def impl(request, repos) -> Repositories:
    if request.param == "mock":
        return repos
    raise NotImplementedError(request.param)


def _all_sessions(r: Repositories, pet_id: int):
    return r.sessions.list(pet_id, limit=1_000_000).items


def test_timestamps_are_utc_and_durations_stored(impl):
    for s in _all_sessions(impl, 1)[:500]:
        assert s.start_ts.tzinfo is not None and s.start_ts.utcoffset() == timedelta(0)
        assert s.end_ts > s.start_ts
        assert s.duration_s == int((s.end_ts - s.start_ts).total_seconds())
        assert 0 <= s.confidence <= 1


def test_sessions_do_not_overlap_per_pet(impl):
    for pet_id in (1, 2):
        ordered = sorted(_all_sessions(impl, pet_id), key=lambda s: s.start_ts)
        for a, b in zip(ordered, ordered[1:]):
            assert a.end_ts <= b.start_ts, (a, b)


def test_list_is_newest_first_and_pages_by_keyset(impl):
    first = impl.sessions.list(1, limit=10)
    assert first.has_more
    keys = [(s.start_ts, s.session_id) for s in first.items]
    assert keys == sorted(keys, reverse=True)
    last = first.items[-1]
    second = impl.sessions.list(1, limit=10, after=(last.start_ts, last.session_id))
    assert all((s.start_ts, s.session_id) < (last.start_ts, last.session_id) for s in second.items)


def test_list_overlapping_includes_boundary_crossers(impl):
    lo, hi = NOW - timedelta(days=3), NOW - timedelta(days=2)
    hits = impl.sessions.list_overlapping(1, lo, hi)
    assert hits == sorted(hits, key=lambda s: s.start_ts)
    assert all(s.start_ts < hi and s.end_ts > lo for s in hits)
    starting_inside = impl.sessions.list(1, start=lo, end=hi, limit=100_000).items
    assert {s.session_id for s in starting_inside} <= {s.session_id for s in hits}


def test_decisions_link_to_existing_toy_sessions(impl):
    toy_id = next(t.id for t in impl.activity_types.list_all() if t.key == "toy_interaction")
    decisions = impl.decisions.list(1, limit=1_000_000).items
    assert decisions
    for d in decisions:
        if d.decision == "skipped":
            assert d.outcome is None
        if d.outcome and d.outcome.session_id:
            s = impl.sessions.get(d.outcome.session_id)
            assert s is not None and s.type_id == toy_id and s.start_ts >= d.ts
            assert impl.decisions.get_for_session(s.session_id) == d


def test_nothing_in_the_future(impl):
    assert max(s.end_ts for s in _all_sessions(impl, 1)) <= NOW
    assert max(d.ts for d in impl.decisions.list(1, limit=1_000_000).items) <= NOW


def test_settings_have_ranges(impl):
    for s in impl.settings.get_all():
        assert s.scope in ("owner", "team")
        assert s.allowed, s.key


def test_soft_deleted_pets_keep_history(impl):
    impl.pets.soft_delete(2)
    assert [p.pet_id for p in impl.pets.list_by_user(1)] == [1]
    assert impl.pets.get(2) is None and impl.pets.get(2, include_deleted=True) is not None
    assert _all_sessions(impl, 2)
