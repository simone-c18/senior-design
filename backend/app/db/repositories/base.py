"""Interfaces between the API and the data layer.

The API only uses these classes. app/db/mock implements them in memory. The
SQLite version implements the same classes and is turned on with
DATA_BACKEND=db, with no router changes.

Every implementation must follow these rules (tested in tests/test_repository_contract.py):

* Datetimes are timezone-aware UTC.
* duration_s is stored, not recomputed.
* Paged lists are newest first, ties broken by id (newest id first).
* confidence is a float from 0 to 1.
* Soft-deleted pets keep their history but are left out of list_by_user.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date, datetime
from typing import Any, Literal, Sequence

DecisionKind = Literal["activated", "skipped"]
OutcomeResult = Literal["engaged", "delayed", "ignored"]
SettingScope = Literal["owner", "team"]


# --------------------------------------------------------------------------- records


@dataclass(frozen=True)
class User:
    user_id: int
    username: str
    created_at: datetime


@dataclass(frozen=True)
class Pet:
    pet_id: int
    user_id: int
    name: str
    birthday: date | None
    coat_color: str | None
    photo_path: str | None
    is_monitored: bool
    deleted_at: datetime | None = None


@dataclass(frozen=True)
class ActivityType:
    id: int
    key: str
    label: str
    color: str
    enabled: bool = True


@dataclass(frozen=True)
class Session:
    session_id: int
    pet_id: int
    type_id: int
    start_ts: datetime
    end_ts: datetime
    duration_s: int
    confidence: float
    reference_frame: str | None
    model_version: str


@dataclass(frozen=True)
class Outcome:
    result: OutcomeResult
    response_delay_s: float | None
    session_id: int | None


@dataclass(frozen=True)
class Decision:
    decision_id: int
    pet_id: int
    ts: datetime
    decision: DecisionKind
    reason_code: str
    reason_text: str
    outcome: Outcome | None


@dataclass(frozen=True)
class Setting:
    key: str
    value: Any
    scope: SettingScope
    default: Any
    # Allowed values, by type:
    #   number -> {"min": .., "max": ..}
    #   time   -> {"pattern": "HH:MM"}
    #   region -> {"min": 0, "max": 1} for each of x1, y1, x2, y2
    allowed: dict[str, Any]
    description: str = ""


@dataclass(frozen=True)
class SessionPage:
    items: Sequence[Session]
    has_more: bool


@dataclass(frozen=True)
class DecisionPage:
    items: Sequence[Decision]
    has_more: bool


# Paging cursor: (timestamp, id) of the last item on the previous page.
Keyset = tuple[datetime, int]


# --------------------------------------------------------------------------- interfaces


class UserRepo(ABC):
    @abstractmethod
    def get(self, user_id: int) -> User | None: ...

    @abstractmethod
    def get_by_username(self, username: str) -> User | None:
        """Case-insensitive lookup."""

    @abstractmethod
    def create(self, username: str) -> User: ...

    @abstractmethod
    def count(self) -> int: ...


class PetRepo(ABC):
    @abstractmethod
    def list_by_user(self, user_id: int) -> list[Pet]:
        """Pets that are not soft-deleted, oldest first."""

    @abstractmethod
    def get(self, pet_id: int, include_deleted: bool = False) -> Pet | None: ...

    @abstractmethod
    def create(
        self,
        user_id: int,
        name: str,
        birthday: date | None,
        coat_color: str | None,
        is_monitored: bool,
    ) -> Pet: ...

    @abstractmethod
    def update(self, pet_id: int, **fields: Any) -> Pet:
        """Update name, birthday, coat_color, photo_path or is_monitored.

        Setting is_monitored=True unsets it on the user's other pets.
        """

    @abstractmethod
    def soft_delete(self, pet_id: int) -> None: ...

    @abstractmethod
    def save_photo(self, pet_id: int, data: bytes, content_type: str) -> str:
        """Store the photo and return the stored path."""

    @abstractmethod
    def load_photo(self, pet_id: int) -> tuple[bytes, str] | None:
        """Return (bytes, content_type) or None."""


class ActivityTypeRepo(ABC):
    @abstractmethod
    def list_enabled(self) -> list[ActivityType]: ...

    @abstractmethod
    def list_all(self) -> list[ActivityType]: ...


class SessionRepo(ABC):
    @abstractmethod
    def list(
        self,
        pet_id: int,
        start: datetime | None = None,
        end: datetime | None = None,
        type_ids: Sequence[int] | None = None,
        min_duration_s: int | None = None,
        limit: int = 50,
        after: Keyset | None = None,
    ) -> SessionPage:
        """Sessions that *start* in [start, end), newest first, paged by keyset."""

    @abstractmethod
    def list_overlapping(
        self,
        pet_id: int,
        start: datetime,
        end: datetime,
        type_ids: Sequence[int] | None = None,
    ) -> list[Session]:
        """Sessions that overlap [start, end) at all, oldest first.

        Used by the calendar views.
        """

    @abstractmethod
    def get(self, session_id: int) -> Session | None: ...


class DecisionRepo(ABC):
    @abstractmethod
    def list(
        self,
        pet_id: int,
        start: datetime | None = None,
        end: datetime | None = None,
        decision: DecisionKind | None = None,
        limit: int = 50,
        after: Keyset | None = None,
    ) -> DecisionPage:
        """Decisions with ts in [start, end), newest first, paged by keyset."""

    @abstractmethod
    def list_range(self, pet_id: int, start: datetime, end: datetime) -> list[Decision]:
        """Every decision with ts in [start, end), oldest first."""

    @abstractmethod
    def get_for_session(self, session_id: int) -> Decision | None:
        """The decision whose outcome links to this session, if any."""


class SettingsRepo(ABC):
    @abstractmethod
    def get_all(self, scope: SettingScope | None = None) -> list[Setting]: ...

    @abstractmethod
    def get(self, key: str) -> Setting | None: ...

    @abstractmethod
    def update(self, values: dict[str, Any]) -> list[Setting]:
        """Write already-validated values; return the updated settings."""


class HealthRepo(ABC):
    @abstractmethod
    def is_writable(self) -> bool:
        """True if the store accepts writes."""


@dataclass
class Repositories:
    """All repositories, passed to the routers as one dependency."""

    users: UserRepo
    pets: PetRepo
    activity_types: ActivityTypeRepo
    sessions: SessionRepo
    decisions: DecisionRepo
    settings: SettingsRepo
    health: HealthRepo
