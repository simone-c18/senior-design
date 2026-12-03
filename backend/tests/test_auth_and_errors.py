from tests.conftest import assert_error

API = "/api/v1"


def test_health_needs_no_login(anon):
    r = anon.get(f"{API}/system/health")
    assert r.status_code == 200
    body = r.json()
    assert body["camera"] == "offline"
    assert body["db_writable"] is True
    assert body["data_backend"] == "mock"


def test_data_endpoints_require_login(anon):
    for path in ["/auth/me", "/pets", "/activity-types", "/activity/sessions", "/calendar/day",
                 "/settings", "/status", "/toy/decisions"]:
        assert_error(anon.get(API + path), 401, "unauthorized")


def test_login_me_logout(anon):
    r = anon.post(f"{API}/auth/login", json={"username": "  CatOwner "})
    assert r.status_code == 200
    token = r.json()["token"]
    assert anon.get(f"{API}/auth/me").json()["username"] == "catowner"

    # Bearer header works too (no cookie).
    anon.cookies.clear()
    assert anon.get(f"{API}/auth/me", headers={"Authorization": f"Bearer {token}"}).status_code == 200

    assert anon.post(f"{API}/auth/logout", headers={"Authorization": f"Bearer {token}"}).status_code == 204
    assert_error(anon.get(f"{API}/auth/me", headers={"Authorization": f"Bearer {token}"}), 401)


def test_login_unknown_user(anon):
    assert_error(anon.post(f"{API}/auth/login", json={"username": "nobody"}), 401, "unknown_user")


def test_register_is_first_run_only(anon):
    assert_error(anon.post(f"{API}/auth/register", json={"username": "second"}), 409, "registration_closed")


def test_register_with_multiple_users(make_client):
    c = make_client(allow_multiple_users=True)
    r = c.post(f"{API}/auth/register", json={"username": "newowner"})
    assert r.status_code == 201
    assert r.json()["user"]["username"] == "newowner"
    assert c.get(f"{API}/auth/me").json()["username"] == "newowner"  # logged in by cookie
    assert c.get(f"{API}/pets").json() == []
    assert_error(c.get(f"{API}/activity/sessions"), 404, "no_pet")
    assert_error(c.post(f"{API}/auth/register", json={"username": "NewOwner"}), 409, "username_taken")


def test_validation_errors_use_standard_shape(anon):
    err = assert_error(anon.post(f"{API}/auth/login", json={"username": "bad name!"}), 422, "validation_error")
    assert err["details"][0]["loc"] == ["body", "username"]
    assert_error(anon.post(f"{API}/auth/login", content=b"not json",
                           headers={"content-type": "application/json"}), 422)


def test_unknown_route_and_method(anon):
    assert_error(anon.get(f"{API}/does-not-exist"), 404, "not_found")
    assert_error(anon.delete(f"{API}/system/health"), 405, "method_not_allowed")


def test_stub_endpoints_return_501(client):
    for path in ["/stats/summary", "/stats/heatmap", "/stats/by-weekday", "/stats/timeseries",
                 "/insights/alerts", "/toy/summary", "/toy/engagement", "/system/metrics"]:
        err = assert_error(client.get(API + path), 501, "not_implemented")
        assert err["details"]["phase"] in (3, 4)


def test_openapi_lists_whole_contract(anon):
    paths = anon.get("/openapi.json").json()["paths"]
    for p in ["/api/v1/activity/sessions", "/api/v1/calendar/day", "/api/v1/stats/summary",
              "/api/v1/toy/engagement", "/api/v1/settings", "/api/v1/pets/{pet_id}/photo"]:
        assert p in paths
