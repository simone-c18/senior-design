"""Live cat and camera state, read by GET /status and /system/health.

The detection pipeline (not built yet) will call record_message for each
detection and set_tracker when the cat's activity changes. Until then the
state stays idle and the camera shows offline.
"""

from __future__ import annotations

import threading
import time
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal

TrackerState = Literal["idle", "starting", "active", "ending"]
ToyLink = Literal["ok", "unreachable", "unknown"]


@dataclass(frozen=True)
class TrackerSnapshot:
    pet_id: int | None
    tracker_state: TrackerState
    type_id: int | None
    started_ts: datetime | None
    in_play_area: bool


class LiveState:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._tracker = TrackerSnapshot(None, "idle", None, None, False)
        self._last_message_ts: datetime | None = None
        self._toy_link: ToyLink = "unknown"
        # Recent messages, for /system/metrics.
        self._recent: deque[tuple[float, bool, float | None]] = deque(maxlen=2000)

    # ---- writers (ingest side) ----
    def record_message(self, *, accepted: bool = True, processing_ms: float | None = None) -> None:
        with self._lock:
            if accepted:
                self._last_message_ts = datetime.now(timezone.utc)
            self._recent.append((time.monotonic(), accepted, processing_ms))

    def set_tracker(self, snapshot: TrackerSnapshot) -> None:
        with self._lock:
            self._tracker = snapshot

    def set_toy_link(self, status: ToyLink) -> None:
        with self._lock:
            self._toy_link = status

    # ---- readers (dashboard side) ----
    @property
    def tracker(self) -> TrackerSnapshot:
        return self._tracker

    @property
    def last_message_ts(self) -> datetime | None:
        return self._last_message_ts

    @property
    def toy_link(self) -> ToyLink:
        return self._toy_link

    def camera_online(self, offline_after_s: float) -> bool:
        ts = self._last_message_ts
        if ts is None:
            return False
        return (datetime.now(timezone.utc) - ts).total_seconds() <= offline_after_s
