"""Starting point for monitoring what the cat does after the toy activates.

Outcomes: engaged (with response delay), ignored,
left, unknown. The dashboard API's current stored Outcome contract only has
engaged/delayed/ignored
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Literal

from app.enrichment.contracts import ActivityLabel

FeedbackOutcome = Literal["engaged", "ignored", "left", "unknown"]


@dataclass(frozen=True, slots=True)
class ActivationObservation:
    activation_ts: datetime
    deadline_ts: datetime
    outcome: FeedbackOutcome | None = None
    response_delay_s: float | None = None
    linked_session_id: int | None = None


class ResponseMonitor:
    def start(self, activated_at: datetime, window_s: int = 120) -> None:
        # TODO: open a response window after a successful toy activation.
        raise NotImplementedError("ResponseMonitor.start is scaffold only")

    def observe(self, activity: ActivityLabel, observed_at: datetime, session_id: int | None = None):
        # TODO: detect play/toy interaction, near-but-no-play, and leaving.
        raise NotImplementedError("ResponseMonitor.observe is scaffold only")

    def camera_interrupted(self, interrupted_at: datetime):
        # TODO: resolve an open response window as unknown.
        raise NotImplementedError("ResponseMonitor.camera_interrupted is scaffold only")

    def tick(self, now: datetime):
        # TODO: resolve the window at its deadline (ignored if cat stayed nearby).
        raise NotImplementedError("ResponseMonitor.tick is scaffold only")
