"""Enrichment thresholds.

Runtime values should eventually be read from the existing SettingsRepo (keys in backend/mock_data/settings.json).
"""
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class EnrichmentConfig:
    confidence_threshold: float = 0.5
    start_debounce_s: float = 2.0
    end_grace_s: float = 8.0
    near_toy_dwell_s: float = 10.0
    no_recent_play_min: int = 30
    daily_play_target_min: int = 30
    daily_activation_limit: int = 10
    cooldown_min: int = 30
    quiet_hours_start: str = "22:00"
    quiet_hours_end: str = "07:00"
    toy_run_duration_s: int = 60
    toy_max_run_duration_s: int = 60
    response_window_s: int = 120

    def __post_init__(self) -> None:
        if not 0 <= self.confidence_threshold <= 1:
            raise ValueError("confidence_threshold must be between 0 and 1")
        if min(self.start_debounce_s, self.end_grace_s, self.near_toy_dwell_s) < 0:
            raise ValueError("timing thresholds cannot be negative")
