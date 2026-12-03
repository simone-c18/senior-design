from datetime import datetime

from tests.conftest import assert_error

API = "/api/v1"


def _ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def test_activity_types(client):
    types = client.get(f"{API}/activity-types").json()
    assert [t["key"] for t in types] == ["eating_drinking", "resting", "playing", "toy_interaction"]
    assert all(set(t) == {"id", "key", "label", "color"} for t in types)


def test_sessions_page_through_everything_once(client, repos):
    seen, cursor = [], None
    while True:
        params = {"limit": 500}
        if cursor:
            params["cursor"] = cursor
        body = client.get(f"{API}/activity/sessions", params=params).json()
        seen.extend(body["items"])
        cursor = body["next_cursor"]
        if not cursor:
            break
    ids = [s["session_id"] for s in seen]
    assert len(ids) == len(set(ids))
    expected = repos.sessions.list(1, limit=100_000).items
    assert len(ids) == len(expected)
    starts = [_ts(s["start_ts"]) for s in seen]
    assert starts == sorted(starts, reverse=True)
    assert all(s["pet_id"] == 1 for s in seen)


def test_session_item_shape(client):
    item = client.get(f"{API}/activity/sessions", params={"limit": 1}).json()["items"][0]
    assert set(item) == {"session_id", "pet_id", "activity_type", "start_ts", "end_ts", "duration_s",
                         "confidence_avg", "reference_frame_url", "model_version"}
    assert item["start_ts"].endswith("Z")
    assert int((_ts(item["end_ts"]) - _ts(item["start_ts"])).total_seconds()) == item["duration_s"]


def test_filter_by_type_key_or_id(client):
    by_key = client.get(f"{API}/activity/sessions", params={"activity_type": "playing", "limit": 50}).json()
    by_id = client.get(f"{API}/activity/sessions", params={"activity_type": "3", "limit": 50}).json()
    assert by_key == by_id
    assert {s["activity_type"]["key"] for s in by_key["items"]} == {"playing"}

    both = client.get(f"{API}/activity/sessions",
                      params=[("activity_type", "playing"), ("activity_type", "toy_interaction")]).json()
    assert {s["activity_type"]["key"] for s in both["items"]} <= {"playing", "toy_interaction"}
    assert_error(client.get(f"{API}/activity/sessions", params={"activity_type": "flying"}),
                 422, "unknown_activity_type")


def test_time_window_and_min_duration(client):
    params = {"from": "2026-11-20T00:00:00Z", "to": "2026-11-21T00:00:00Z", "min_duration_s": 600, "limit": 500}
    items = client.get(f"{API}/activity/sessions", params=params).json()["items"]
    assert items
    for s in items:
        assert _ts("2026-11-20T00:00:00Z") <= _ts(s["start_ts"]) < _ts("2026-11-21T00:00:00Z")
        assert s["duration_s"] >= 600
    assert_error(client.get(f"{API}/activity/sessions",
                            params={"from": "2026-11-21T00:00:00Z", "to": "2026-11-20T00:00:00Z"}),
                 422, "invalid_range")


def test_bad_params(client):
    assert_error(client.get(f"{API}/activity/sessions", params={"limit": 501}), 422)
    assert_error(client.get(f"{API}/activity/sessions", params={"limit": 0}), 422)
    assert_error(client.get(f"{API}/activity/sessions", params={"cursor": "garbage!!"}), 422, "invalid_cursor")
    assert_error(client.get(f"{API}/activity/sessions", params={"tz": "Not/AZone"}), 422, "invalid_timezone")
    assert_error(client.get(f"{API}/activity/sessions", params={"from": "yesterday"}), 422)
    assert_error(client.get(f"{API}/activity/sessions", params={"pet_id": 999}), 404)
    # The app keeps serving afterwards.
    assert client.get(f"{API}/activity/sessions").status_code == 200


def test_pet_scoping(client):
    tofu = client.get(f"{API}/activity/sessions", params={"pet_id": 2, "limit": 5}).json()["items"]
    assert tofu and all(s["pet_id"] == 2 for s in tofu)


def test_session_detail_links_toy_decision(client, repos):
    linked = next(d for d in repos.decisions.list(1, limit=10_000).items
                  if d.outcome and d.outcome.session_id)
    body = client.get(f"{API}/activity/sessions/{linked.outcome.session_id}").json()
    assert body["activity_type"]["key"] == "toy_interaction"
    assert body["toy_decision"]["decision_id"] == linked.decision_id

    plain = client.get(f"{API}/activity/sessions", params={"activity_type": "resting", "limit": 1}).json()["items"][0]
    assert client.get(f"{API}/activity/sessions/{plain['session_id']}").json()["toy_decision"] is None
    assert_error(client.get(f"{API}/activity/sessions/99999999"), 404)


def test_session_frame(client):
    item = client.get(f"{API}/activity/sessions", params={"limit": 1}).json()["items"][0]
    r = client.get(item["reference_frame_url"])
    assert r.status_code == 200
    assert r.headers["content-type"] == "image/png"
    assert r.content.startswith(b"\x89PNG")


def test_toy_decisions(client):
    body = client.get(f"{API}/toy/decisions", params={"decision": "skipped", "limit": 20}).json()
    assert body["items"] and all(d["decision"] == "skipped" and d["outcome"] is None for d in body["items"])
    nxt = client.get(f"{API}/toy/decisions",
                     params={"decision": "skipped", "limit": 20, "cursor": body["next_cursor"]}).json()
    assert not {d["decision_id"] for d in body["items"]} & {d["decision_id"] for d in nxt["items"]}
    activated = client.get(f"{API}/toy/decisions", params={"decision": "activated"}).json()["items"]
    assert {d["reason_code"] for d in activated} == {"near_toy_no_recent_play"}


def test_status_without_tracker(client):
    body = client.get(f"{API}/status").json()
    assert body == {"pet_id": 1, "tracker_state": "idle", "activity_type": None, "started_ts": None,
                    "elapsed_s": None, "in_play_area": False, "camera": "offline", "last_message_ts": None}


def test_status_reads_live_state(client):
    from datetime import datetime, timedelta, timezone

    from app.live.state import TrackerSnapshot

    live = client.app.state.live
    live.record_message()
    live.set_tracker(TrackerSnapshot(1, "active", 3, datetime.now(timezone.utc) - timedelta(seconds=90), True))
    body = client.get(f"{API}/status").json()
    assert body["tracker_state"] == "active"
    assert body["activity_type"]["key"] == "playing"
    assert 89 <= body["elapsed_s"] <= 95
    assert body["camera"] == "online"
    assert client.get(f"{API}/system/health").json()["camera"] == "online"
