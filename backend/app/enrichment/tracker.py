"""Detection-to-session tracker scaffold.

tarting point for converting individual detections into continuous activity sessions.

implement the Idle/Starting/Active debounce state machine  (2s start debounce, 8s end grace by default).
Use detection timestamps, not datetime.now(), so replay tests are deterministic.
"""
from __future__ import annotations

from app.enrichment.config import EnrichmentConfig
from app.enrichment.contracts import ActivitySession, Detection


class ActivityTracker:
    def __init__(self, config: EnrichmentConfig | None = None) -> None:
        self.config = config or EnrichmentConfig()
        # TODO: add explicit Idle/Starting/Active state and current-session data.

    def on_detection(self, detection: Detection) -> list[ActivitySession]:
        """Accept one cleaned detection and return any sessions that just closed."""
        # TODO: ignore low-confidence detections; debounce starts; tolerate short
        # gaps; close immediately on a confirmed activity switch.
        raise NotImplementedError("ActivityTracker.on_detection is scaffold only")

    def tick(self, now) -> list[ActivitySession]:
        """Close stale sessions when detections stop arriving."""
        # TODO: call periodically (approximately once per second).
        raise NotImplementedError("ActivityTracker.tick is scaffold only")

    def close_for_disconnect(self) -> list[ActivitySession]:
        """Close an open session at its last observed detection on feed loss."""
        # TODO: mark interrupted feed state for the response monitor as well.
        raise NotImplementedError("ActivityTracker.close_for_disconnect is scaffold only")
