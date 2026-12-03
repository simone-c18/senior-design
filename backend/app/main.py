"""Cat-A-Log backend: dashboard API (REST under /api/v1) + built frontend.

Run:  uvicorn app.main:app --reload            (from backend/)
Docs: http://localhost:8000/docs
"""

from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api import activity, auth, calendar, pets, settings, stats, system, toy
from app.api.deps import TokenStore
from app.config import Config, get_config
from app.db.factory import build_repositories
from app.db.repositories.base import Repositories
from app.errors import install_error_handlers
from app.live.state import LiveState

API_PREFIX = "/api/v1"

TAGS = [
    {"name": "auth", "description": "Local username login (Account, Fig. 4)."},
    {"name": "pets", "description": "Pet profiles (Account, Fig. 4)."},
    {"name": "activity", "description": "Activity types, session history and live status (Overview)."},
    {"name": "calendar", "description": "Calendar page (Fig. 6)."},
    {"name": "toy", "description": "Play & Toy page (Fig. 5)."},
    {"name": "stats", "description": "Trends page (Fig. 3). Phase 3."},
    {"name": "settings", "description": "Owner and team settings."},
    {"name": "system", "description": "Team-facing health and metrics."},
]


def create_app(config: Config | None = None, repos: Repositories | None = None) -> FastAPI:
    config = config or get_config()
    logging.basicConfig(level=logging.INFO)

    app = FastAPI(
        title="Cat-A-Log API",
        version="0.1.0",
        description="Dashboard API for the Cat-A-Log Raspberry Pi cat monitor. "
        "All timestamps are UTC (ISO 8601); durations are seconds.",
        openapi_tags=TAGS,
    )
    app.state.config = config
    app.state.repos = repos or build_repositories(config)
    app.state.live = LiveState()
    app.state.tokens = TokenStore()

    install_error_handlers(app)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    for module in (auth, pets, activity, calendar, toy, stats, settings, system):
        app.include_router(module.router, prefix=API_PREFIX)

    _mount_frontend(app, config)
    return app


def _mount_frontend(app: FastAPI, config: Config) -> None:
    """Serve the built frontend from this server."""
    dist = config.frontend_dist
    index = dist / "index.html"
    if not index.is_file():
        return
    if (dist / "assets").is_dir():
        app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        if path.startswith(("api/", "ws/")):
            raise StarletteHTTPException(404)
        candidate = (dist / path).resolve()
        if path and candidate.is_relative_to(dist.resolve()) and candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(index)


app = create_app()
