"""Picks the repository implementation from DATA_BACKEND (mock | db)."""

from __future__ import annotations

from app.config import Config
from app.db.repositories.base import Repositories


def build_repositories(config: Config) -> Repositories:
    if config.data_backend == "mock":
        from app.db.mock.repositories import build_mock_repositories

        return build_mock_repositories(
            config.mock_data_dir,
            seed=config.mock_seed,
            days=config.mock_days,
            tz_name=config.mock_timezone,
        )
    if config.data_backend == "db":
        # The database owner's SQLite implementation plugs in here, e.g.
        #   from app.db.sqlite.repositories import build_sqlite_repositories
        #   return build_sqlite_repositories(config)
        raise RuntimeError(
            "DATA_BACKEND=db is not available yet: the SQLite repositories have not "
            "been delivered. Use DATA_BACKEND=mock."
        )
    raise RuntimeError(f"Unknown DATA_BACKEND {config.data_backend!r} (expected mock or db)")
