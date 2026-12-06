"""Single entry point for the enrichment pipeline (not wired into app startup yet).

Intended central entry point that connects tracking, decision-making, and feedback.

can run on the simulator
"""
from __future__ import annotations

from app.enrichment.config import EnrichmentConfig
from app.enrichment.contracts import Detection
from app.enrichment.feedback import ResponseMonitor
from app.enrichment.rules import EnrichmentRules
from app.enrichment.tracker import ActivityTracker


class EnrichmentService:
    def __init__(self, config: EnrichmentConfig | None = None) -> None:
        self.config = config or EnrichmentConfig()
        self.tracker = ActivityTracker(self.config)
        self.rules = EnrichmentRules(self.config)
        self.feedback = ResponseMonitor()
        # TODO: inject HistoryProvider, SessionWriter, DecisionWriter, ToyController.
        # TODO: publish safe snapshots to app.live.state.LiveState for GET /status.
        # TODO: never let a database/toy adapter failure crash detection tracking.

    def on_detection(self, detection: Detection):
        """Process one already-cleaned detection from the vision adapter."""
        # TODO: validate pet scope, record message health, update tracker,
        # persist completed sessions through the DB adapter, evaluate rules,
        # issue safe toy commands, and return a structured processing result.
        raise NotImplementedError("EnrichmentService.on_detection is scaffold only")

    def tick(self, now):
        """Run periodic tracker expiry, decision checks, and response deadlines."""
        # TODO: scheduler/async task is owned by app integration, not this class.
        raise NotImplementedError("EnrichmentService.tick is scaffold only")

    def on_vision_disconnect(self):
        # TODO: close open session and pause activations until feed recovers.
        raise NotImplementedError("EnrichmentService.on_vision_disconnect is scaffold only")
