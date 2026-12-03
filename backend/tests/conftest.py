from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from app.config import Config
from app.db.mock.repositories import build_mock_repositories
from app.main import create_app

# Fixed "now" so the seeded data is identical on every run.
NOW = datetime(2026, 11, 30, 17, 0, tzinfo=timezone.utc)


@pytest.fixture
def config() -> Config:
    return Config()


@pytest.fixture
def repos(config):
    return build_mock_repositories(config.mock_data_dir, seed=42, days=90,
                                   tz_name="America/New_York", now=NOW)


@pytest.fixture
def make_client(config, repos):
    def _make(**overrides) -> TestClient:
        return TestClient(create_app(replace(config, **overrides), repos))
    return _make


@pytest.fixture
def anon(make_client) -> TestClient:
    return make_client()


@pytest.fixture
def client(anon) -> TestClient:
    r = anon.post("/api/v1/auth/login", json={"username": "catowner"})
    assert r.status_code == 200
    return anon


def assert_error(response, status: int, code: str | None = None) -> dict:
    assert response.status_code == status, response.text
    body = response.json()
    assert set(body) == {"error"}
    assert set(body["error"]) == {"code", "message", "details"}
    if code:
        assert body["error"]["code"] == code
    return body["error"]
