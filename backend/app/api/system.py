"""System health and metrics."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter

from app.api.common import STUB_ERRORS, not_built
from app.api.deps import Cfg, CurrentUser, Live, Repos
from app.schemas import HealthOut, MetricsOut

router = APIRouter(prefix="/system", tags=["system"])

_THERMAL = Path("/sys/class/thermal/thermal_zone0/temp")


def _cpu_temp_c() -> float | None:
    try:
        return round(int(_THERMAL.read_text().strip()) / 1000, 1)
    except (OSError, ValueError):
        return None


@router.get("/health", response_model=HealthOut)
def health(repos: Repos, live: Live, cfg: Cfg):
    """Works without login, so monitors and the frontend can always check it."""
    camera_online = live.camera_online(cfg.camera_offline_after_s)
    try:
        writable = repos.health.is_writable()
    except Exception:
        writable = False
    return HealthOut(
        status="ok" if writable else "degraded",
        camera="online" if camera_online else "offline",
        last_message_ts=live.last_message_ts,
        toy_link=live.toy_link,
        db_writable=writable,
        cpu_temp_c=_cpu_temp_c(),
        data_backend=cfg.data_backend,
        server_time=datetime.now(timezone.utc).replace(microsecond=0),
    )


@router.get("/metrics", response_model=MetricsOut, responses=STUB_ERRORS)
def metrics(_: CurrentUser):
    """Messages/s, confidence per class, rejection rate, processing time. **Phase 4.**"""
    not_built(4, "GET /system/metrics")
