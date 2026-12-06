"""Defines the data structures shared by the system: detections, activity sessions, decisions, toy status, and activity labels.

confirm the detection field names and activity labels with
the vision/ML owner before wiring this to a real WebSocket or model output.
The dashboard's existing activity types are in backend/mock_data/activity_types.json.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

class ActivityLabel(StrEnum):
    EATING = "eating"
    DRINKING = "drinking"
    PLAYING = "playing"
    WALKING = "walking"
    LOUNGING = "lounging"
    TOY_INTERACTION = "interacting_with_toy"
    NONE = "none"


@dataclass(frozen=True, slots=True)
class Detection:
    """One cleaned vision result; this is NOT raw YOLO output."""

    captured_at: datetime
    activity: ActivityLabel
    confidence: float
    near_toy: bool
    pet_id: int | None = None
    reference_frame: str | None = None
    model_version: str = "unknown"

    def __post_init__(self) -> None:
        if self.captured_at.tzinfo is None:
            raise ValueError("captured_at must be timezone-aware (UTC expected)")
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("confidence must be between 0 and 1")


@dataclass(frozen=True, slots=True)
class ActivitySession:
    """A confirmed continuous activity period produced by the tracker."""

    pet_id: int | None
    activity: ActivityLabel
    start_ts: datetime
    end_ts: datetime
    duration_s: int
    confidence_avg: float
    reference_frame: str | None = None
    model_version: str = "unknown"


@dataclass(frozen=True, slots=True)
class EnrichmentDecision:
    """Explainable result of one enrichment evaluation."""

    pet_id: int | None
    ts: datetime
    decision: str  # "activated" or "skipped"; narrowed when API adapter is added
    reason_code: str
    reason_text: str
    rule_fired: str | None = None


@dataclass(frozen=True, slots=True)
class ToyStatus:
    connected: bool = False
    running: bool = False
    faulted: bool = False
