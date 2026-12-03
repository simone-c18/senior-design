"""Request and response models: the API contract the frontend uses.

Timestamps are UTC ISO 8601 ending in Z. Durations are whole seconds.
Activity types are always sent as {id, key, label, color}.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ApiModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# --------------------------------------------------------------------------- common


class ErrorDetail(ApiModel):
    code: str = Field(examples=["not_found"])
    message: str
    details: Any | None = None


class ErrorResponse(ApiModel):
    error: ErrorDetail


class ActivityTypeOut(ApiModel):
    id: int
    key: str = Field(examples=["eating_drinking"])
    label: str = Field(examples=["Eating / drinking"])
    color: str = Field(examples=["#F59E0B"])


# --------------------------------------------------------------------------- auth

USERNAME_PATTERN = r"^[A-Za-z0-9_.-]+$"


class UsernameRequest(ApiModel):
    username: str = Field(min_length=1, max_length=32, pattern=USERNAME_PATTERN, examples=["catowner"])

    @field_validator("username", mode="before")
    @classmethod
    def _strip(cls, v: Any) -> Any:
        return v.strip() if isinstance(v, str) else v


class UserOut(ApiModel):
    user_id: int
    username: str
    created_at: datetime


class LoginResponse(ApiModel):
    user: UserOut
    token: str = Field(
        description="Also set as an HttpOnly cookie. Send as 'Authorization: Bearer <token>' "
        "if cookies are not available."
    )


# --------------------------------------------------------------------------- pets


class PetCreate(ApiModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=40, examples=["Miso"])
    birthday: date | None = Field(default=None, examples=["2021-03-14"])
    coat_color: str | None = Field(default=None, max_length=40, examples=["Gray tabby"])
    is_monitored: bool | None = Field(
        default=None,
        description="Mark as the monitored pet. Defaults to true for the user's first pet.",
    )

    @field_validator("name", "coat_color", mode="before")
    @classmethod
    def _strip(cls, v: Any) -> Any:
        return v.strip() if isinstance(v, str) else v

    @field_validator("birthday")
    @classmethod
    def _not_future(cls, v: date | None) -> date | None:
        if v is not None and v > date.today():
            raise ValueError("birthday cannot be in the future")
        return v


class PetUpdate(PetCreate):
    name: str | None = Field(default=None, min_length=1, max_length=40)  # type: ignore[assignment]


class PetOut(ApiModel):
    pet_id: int
    name: str
    birthday: date | None
    coat_color: str | None
    photo_url: str | None = Field(description="Null until a photo is uploaded.")
    is_monitored: bool


# --------------------------------------------------------------------------- activity


class SessionOut(ApiModel):
    session_id: int
    pet_id: int
    activity_type: ActivityTypeOut
    start_ts: datetime
    end_ts: datetime
    duration_s: int
    confidence_avg: float = Field(ge=0, le=1)
    reference_frame_url: str | None
    model_version: str


class SessionPageOut(ApiModel):
    items: list[SessionOut]
    next_cursor: str | None = Field(description="Pass as ?cursor= to get the next page; null at the end.")


class OutcomeOut(ApiModel):
    result: Literal["engaged", "delayed", "ignored"]
    response_delay_s: float | None
    session_id: int | None


class DecisionOut(ApiModel):
    decision_id: int
    pet_id: int
    ts: datetime
    decision: Literal["activated", "skipped"]
    reason_code: str = Field(examples=["near_toy_no_recent_play"])
    reason_text: str = Field(examples=["activated: near toy, no play in 45 minutes"])
    outcome: OutcomeOut | None = Field(description="Null for skipped decisions and while the observation window is open.")


class DecisionPageOut(ApiModel):
    items: list[DecisionOut]
    next_cursor: str | None


class SessionDetailOut(SessionOut):
    toy_decision: DecisionOut | None = Field(description="The toy activation that led to this session, if any.")


# --------------------------------------------------------------------------- status


class ActivityTypeRef(ApiModel):
    id: int
    key: str


class StatusOut(ApiModel):
    pet_id: int | None
    tracker_state: Literal["idle", "starting", "active", "ending"]
    activity_type: ActivityTypeOut | None
    started_ts: datetime | None
    elapsed_s: int | None
    in_play_area: bool
    camera: Literal["online", "offline"]
    last_message_ts: datetime | None


# --------------------------------------------------------------------------- calendar


class TypeTotal(ApiModel):
    activity_type: ActivityTypeOut
    total_s: int = Field(description="Seconds inside the period (sessions crossing a boundary are clipped).")
    count: int = Field(description="Sessions that started inside the period.")


class CalendarDayTile(ApiModel):
    date: date
    active_s: int = Field(description="Seconds of non-resting activity on this local day.")
    counts: dict[str, int] = Field(description="Sessions started per activity-type key.", examples=[{"eating_drinking": 6, "playing": 3}])


class CalendarMonthOut(ApiModel):
    month: str = Field(examples=["2026-11"])
    tz: str
    days: list[CalendarDayTile]


class CalendarYearMonth(ApiModel):
    month: str = Field(examples=["2026-11"])
    active_s: int
    counts: dict[str, int]
    days_with_data: int


class CalendarYearOut(ApiModel):
    year: int
    tz: str
    months: list[CalendarYearMonth]


class TimelineItem(ApiModel):
    session_id: int
    activity_type: ActivityTypeOut
    start_ts: datetime = Field(description="Clipped to the day.")
    end_ts: datetime = Field(description="Clipped to the day.")
    clipped: bool


class DayToyDecision(ApiModel):
    decision_id: int
    ts: datetime
    decision: Literal["activated", "skipped"]
    reason_text: str
    result: Literal["engaged", "delayed", "ignored"] | None


class CalendarDayOut(ApiModel):
    date: date
    tz: str
    day_start: datetime
    day_end: datetime
    active_s: int
    timeline: list[TimelineItem]
    toy_decisions: list[DayToyDecision]
    totals: list[TypeTotal]
    sessions: list[SessionOut] = Field(description="Full sessions (not clipped), oldest first.")


# --------------------------------------------------------------------------- settings


class SettingOut(ApiModel):
    key: str
    value: Any
    scope: Literal["owner", "team"]
    default: Any
    allowed: dict[str, Any]
    description: str


class SettingsOut(ApiModel):
    items: list[SettingOut]


class SettingsUpdate(ApiModel):
    """Only the keys sent are changed. Allowed ranges are listed by GET /settings."""

    model_config = ConfigDict(extra="forbid")

    # owner
    toy_cooldown_min: int | None = None
    quiet_hours_start: str | None = Field(default=None, pattern=r"^([01]\d|2[0-3]):[0-5]\d$", examples=["22:00"])
    quiet_hours_end: str | None = Field(default=None, pattern=r"^([01]\d|2[0-3]):[0-5]\d$", examples=["07:00"])
    daily_activation_limit: int | None = None
    timezone: str | None = Field(default=None, examples=["America/New_York"])
    # team (needs team_mode)
    confidence_threshold: float | None = None
    start_debounce_s: float | None = None
    end_grace_s: float | None = None
    message_rate_hz: float | None = None
    play_area: list[float] | None = Field(default=None, min_length=4, max_length=4, examples=[[0.55, 0.45, 0.95, 0.95]])
    toy_observation_window_s: int | None = None
    toy_engaged_within_s: int | None = None


# --------------------------------------------------------------------------- system


class HealthOut(ApiModel):
    status: Literal["ok", "degraded"]
    camera: Literal["online", "offline"]
    last_message_ts: datetime | None
    toy_link: Literal["ok", "unreachable", "unknown"]
    db_writable: bool
    cpu_temp_c: float | None
    data_backend: str
    server_time: datetime


class MetricsOut(ApiModel):
    window_s: int
    messages_per_s: float
    rejected_rate: float
    avg_processing_ms: float | None
    avg_confidence_by_type: dict[str, float]
    cpu_percent: float | None
    memory_rss_mb: float | None


# --------------------------------------------------------------------------- stats (phase 3 contract)


class SummaryMetrics(ApiModel):
    play_s: float
    meals: float
    drinks: float | None = Field(description="Null while eating and drinking are one activity type.")
    active_s: float


class SummaryOut(ApiModel):
    range: str
    days: int
    daily_avg: SummaryMetrics
    previous: SummaryMetrics | None
    change_pct: dict[str, float | None] | None


class HeatmapCell(ApiModel):
    weekday: int = Field(ge=0, le=6, description="0 = Monday")
    hour: int = Field(ge=0, le=23)
    value: float


class HeatmapOut(ApiModel):
    metric: str
    cells: list[HeatmapCell]
    max: float


class WeekdayAverage(ApiModel):
    weekday: int
    activity_type: ActivityTypeOut
    avg_s: float
    avg_count: float


class ByWeekdayOut(ApiModel):
    items: list[WeekdayAverage]


class TimeseriesPoint(ApiModel):
    t: datetime
    total_s: int
    count: int


class TimeseriesSeries(ApiModel):
    activity_type: ActivityTypeOut
    points: list[TimeseriesPoint]


class TimeseriesOut(ApiModel):
    bucket: Literal["hour", "day", "week", "month"]
    series: list[TimeseriesSeries]


class AlertOut(ApiModel):
    id: str
    type: str
    severity: Literal["info", "warning"]
    message: str
    baseline: float | str | None
    observed: float | str | None
    detected_at: datetime


# --------------------------------------------------------------------------- toy (phase 4 contract)


class ToySummaryOut(ApiModel):
    days: int
    activations: int
    engagement_rate: float | None = Field(description="engaged / activated; null with zero activations.")
    avg_play_session_s: float | None
    avg_play_sessions_per_day: float


class ToyEngagementOut(ApiModel):
    response_breakdown: dict[str, int] = Field(examples=[{"engaged": 12, "delayed": 4, "ignored": 3}])
    engagement_by_time_of_day: list[dict[str, Any]]
    play_sessions_per_day: list[dict[str, Any]]


# --------------------------------------------------------------------------- websocket


class WsMessage(ApiModel):
    type: Literal[
        "snapshot", "state.changed", "session.closed", "toy.decision",
        "toy.outcome", "camera.status", "settings.changed", "ping",
    ]
    ts: datetime
    data: dict[str, Any]
