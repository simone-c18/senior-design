import pytest

from tests.conftest import assert_error

API = "/api/v1"


def _values(body):
    return {s["key"]: s["value"] for s in body["items"]}


def test_get_settings_by_scope(client):
    owner = client.get(f"{API}/settings", params={"scope": "owner"}).json()["items"]
    assert {s["key"] for s in owner} >= {"toy_cooldown_min", "quiet_hours_start", "quiet_hours_end",
                                         "daily_activation_limit"}
    assert all(s["scope"] == "owner" for s in owner)
    cooldown = next(s for s in owner if s["key"] == "toy_cooldown_min")
    assert cooldown["default"] == 30 and cooldown["allowed"] == {"min": 5, "max": 240}
    team = client.get(f"{API}/settings", params={"scope": "team"}).json()["items"]
    assert next(s for s in team if s["key"] == "confidence_threshold")["value"] == 0.5
    assert_error(client.get(f"{API}/settings", params={"scope": "admin"}), 422)


@pytest.mark.parametrize("key,value", [
    ("toy_cooldown_min", 5), ("toy_cooldown_min", 240),
    ("daily_activation_limit", 0), ("daily_activation_limit", 50),
])
def test_patch_at_limits(client, key, value):
    r = client.patch(f"{API}/settings", json={key: value})
    assert r.status_code == 200
    assert _values(r.json())[key] == value
    # Change applies without a restart.
    assert _values(client.get(f"{API}/settings").json())[key] == value


@pytest.mark.parametrize("key,value", [
    ("toy_cooldown_min", 4), ("toy_cooldown_min", 241),
    ("daily_activation_limit", -1), ("daily_activation_limit", 51),
])
def test_patch_out_of_range(client, key, value):
    err = assert_error(client.patch(f"{API}/settings", json={key: value}), 422, "validation_error")
    assert err["details"][0]["loc"] == ["body", key]
    assert _values(client.get(f"{API}/settings").json())[key] != value


def test_quiet_hours_and_timezone(client):
    r = client.patch(f"{API}/settings", json={"quiet_hours_start": "21:30", "quiet_hours_end": "06:45",
                                              "timezone": "America/Chicago"})
    assert r.status_code == 200
    assert _values(r.json())["quiet_hours_start"] == "21:30"
    assert_error(client.patch(f"{API}/settings", json={"quiet_hours_start": "25:00"}), 422)
    assert_error(client.patch(f"{API}/settings", json={"quiet_hours_end": "7am"}), 422)
    assert_error(client.patch(f"{API}/settings", json={"timezone": "Moon/Base"}), 422)


def test_patch_rejects_unknown_null_and_empty(client):
    assert_error(client.patch(f"{API}/settings", json={"warp_speed": 9}), 422)
    assert_error(client.patch(f"{API}/settings", json={"toy_cooldown_min": None}), 422)
    assert_error(client.patch(f"{API}/settings", json={}), 400, "empty_update")
    assert_error(client.patch(f"{API}/settings", json={"toy_cooldown_min": "lots"}), 422)


def test_team_keys_need_team_mode(client):
    err = assert_error(client.patch(f"{API}/settings", json={"confidence_threshold": 0.6}),
                       403, "team_setting_locked")
    assert err["details"]["keys"] == ["confidence_threshold"]


def test_team_mode_allows_team_keys(make_client):
    c = make_client(team_mode=True)
    c.post(f"{API}/auth/login", json={"username": "catowner"})
    r = c.patch(f"{API}/settings", json={"confidence_threshold": 0.6, "play_area": [0.1, 0.2, 0.5, 0.9]})
    assert r.status_code == 200
    assert _values(r.json())["play_area"] == [0.1, 0.2, 0.5, 0.9]
    assert_error(c.patch(f"{API}/settings", json={"confidence_threshold": 1.5}), 422)
    assert_error(c.patch(f"{API}/settings", json={"end_grace_s": 11}), 422)
    assert_error(c.patch(f"{API}/settings", json={"play_area": [0.5, 0.2, 0.1, 0.9]}), 422)
    assert_error(c.patch(f"{API}/settings", json={"play_area": [0.1, 0.2, 0.5]}), 422)
