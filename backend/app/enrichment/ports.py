"""Defines interfaces for communicating with the database and toy hardware without implementing those integrations yet.

placeholder for now
"""
from __future__ import annotations

from datetime import date, datetime
from typing import Protocol

from app.enrichment.contracts import ActivitySession, EnrichmentDecision, ToyStatus


class HistoryProvider(Protocol):
    def last_play_at(self, pet_id: int) -> datetime | None: ...
    def play_seconds_today(self, pet_id: int, day: date) -> int: ...
    def activation_count_today(self, pet_id: int, day: date) -> int: ...
    def recent_ignored_count(self, pet_id: int, limit: int = 3) -> int: ...


class SessionWriter(Protocol):
    def save_session(self, session: ActivitySession) -> None: ...


class DecisionWriter(Protocol):
    def save_decision(self, decision: EnrichmentDecision) -> None: ...


class ToyController(Protocol):
    def status(self) -> ToyStatus: ...
    def activate(self, duration_s: int) -> bool: ...
    def deactivate(self) -> bool: ...
