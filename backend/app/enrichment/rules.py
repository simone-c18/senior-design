"""Starting point for deciding whether the toy should activate.

Rules:
1. Safety gates (toy healthy/idle, cooldown, daily limit, quiet hours, camera).
2. Context gates (near-toy dwell time and an eligible activity).
3. Need rules (no play in the last 30 minutes OR daily play below target).
A failed safety/context gate must never activate the toy.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from app.enrichment.config import EnrichmentConfig
from app.enrichment.contracts import ActivityLabel, ToyStatus


@dataclass(frozen=True, slots=True)
class EnrichmentContext:
    pet_id: int
    now: datetime
    current_activity: ActivityLabel | None
    near_toy_since: datetime | None
    camera_healthy: bool
    toy: ToyStatus
    last_activation_at: datetime | None
    last_play_at: datetime | None
    play_seconds_today: int
    activations_today: int
    recent_ignored_count: int = 0


@dataclass(frozen=True, slots=True)
class RuleResult:
    should_activate: bool
    reason_code: str
    reason_text: str
    rule_fired: str | None = None


class EnrichmentRules:
    def __init__(self, config: EnrichmentConfig | None = None) -> None:
        self.config = config or EnrichmentConfig()

    def evaluate(self, context: EnrichmentContext) -> RuleResult:
        # TODO: implement safety -> context -> need layers in that order.
        # TODO: use local timezone for quiet hours and daily counters.
        # TODO: extend cooldown after repeated ignored outcomes; reset after play.
        raise NotImplementedError("EnrichmentRules.evaluate is scaffold only")
