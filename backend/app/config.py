"""Deployment settings, read from CATALOG_* environment variables.

Settings users change at runtime (cooldown, quiet hours, ...) are in the
SettingsRepo instead.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent


def _bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _list(name: str, default: list[str]) -> list[str]:
    raw = os.getenv(name)
    if raw is None:
        return default
    return [item.strip() for item in raw.split(",") if item.strip()]


@dataclass(frozen=True)
class Config:
    # "mock": in-memory fake data. "db": SQLite (not built yet).
    data_backend: str = "mock"

    mock_data_dir: Path = BACKEND_ROOT / "mock_data"
    mock_seed: int = 42
    mock_days: int = 90
    # Time zone used to place fake meals and naps.
    mock_timezone: str = "America/New_York"

    # Frame image paths are relative to this folder.
    frames_dir: Path = BACKEND_ROOT / "mock_data"

    # If False, only one account can be registered.
    allow_multiple_users: bool = False

    # Team settings can only be changed when this is True.
    team_mode: bool = False

    # Seconds without a detection message before the camera shows offline.
    camera_offline_after_s: float = 10.0

    # Built frontend, served at / if the folder exists.
    frontend_dist: Path = BACKEND_ROOT.parent / "frontend" / "dist"

    # Frontend dev server addresses allowed to call the API.
    cors_origins: list[str] = field(
        default_factory=lambda: ["http://localhost:5173", "http://127.0.0.1:5173"]
    )

    session_cookie_name: str = "catalog_session"


@lru_cache
def get_config() -> Config:
    return Config(
        data_backend=os.getenv("CATALOG_DATA_BACKEND", os.getenv("DATA_BACKEND", "mock")),
        mock_seed=int(os.getenv("CATALOG_MOCK_SEED", "42")),
        mock_days=int(os.getenv("CATALOG_MOCK_DAYS", "90")),
        mock_timezone=os.getenv("CATALOG_MOCK_TIMEZONE", "America/New_York"),
        allow_multiple_users=_bool("CATALOG_ALLOW_MULTIPLE_USERS", False),
        team_mode=_bool("CATALOG_TEAM_MODE", False),
        camera_offline_after_s=float(os.getenv("CATALOG_CAMERA_OFFLINE_AFTER_S", "10")),
        cors_origins=_list(
            "CATALOG_CORS_ORIGINS", ["http://localhost:5173", "http://127.0.0.1:5173"]
        ),
    )
