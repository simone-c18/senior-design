"""In-memory repositories, filled from mock_data/*.json and the seed generator.

Queries are plain list filters: simple, not fast.
"""

from __future__ import annotations

import json
import threading
from copy import deepcopy
from dataclasses import replace
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Sequence

from app.db.mock import seed as seed_module
from app.db.repositories.base import (
    ActivityType,
    ActivityTypeRepo,
    Decision,
    DecisionKind,
    DecisionPage,
    DecisionRepo,
    HealthRepo,
    Keyset,
    Pet,
    PetRepo,
    Repositories,
    Session,
    SessionPage,
    SessionRepo,
    Setting,
    SettingScope,
    SettingsRepo,
    User,
    UserRepo,
)

UTC = timezone.utc


def _parse_ts(raw: str) -> datetime:
    return datetime.fromisoformat(raw.replace("Z", "+00:00")).astimezone(UTC)


class MockUserRepo(UserRepo):
    def __init__(self, users: list[User]) -> None:
        self._users = {u.user_id: u for u in users}
        self._lock = threading.Lock()

    def get(self, user_id: int) -> User | None:
        return self._users.get(user_id)

    def get_by_username(self, username: str) -> User | None:
        wanted = username.strip().lower()
        return next((u for u in self._users.values() if u.username.lower() == wanted), None)

    def create(self, username: str) -> User:
        with self._lock:
            user_id = max(self._users, default=0) + 1
            user = User(user_id=user_id, username=username.strip(), created_at=datetime.now(UTC))
            self._users[user_id] = user
            return user

    def count(self) -> int:
        return len(self._users)


class MockPetRepo(PetRepo):
    def __init__(self, pets: list[Pet]) -> None:
        self._pets = {p.pet_id: p for p in pets}
        self._photos: dict[int, tuple[bytes, str]] = {}
        self._lock = threading.Lock()

    def list_by_user(self, user_id: int) -> list[Pet]:
        return sorted(
            (p for p in self._pets.values() if p.user_id == user_id and p.deleted_at is None),
            key=lambda p: p.pet_id,
        )

    def get(self, pet_id: int, include_deleted: bool = False) -> Pet | None:
        pet = self._pets.get(pet_id)
        if pet is None or (pet.deleted_at is not None and not include_deleted):
            return None
        return pet

    def create(self, user_id, name, birthday, coat_color, is_monitored) -> Pet:
        with self._lock:
            pet_id = max(self._pets, default=0) + 1
            pet = Pet(pet_id, user_id, name, birthday, coat_color, None, False)
            self._pets[pet_id] = pet
        if is_monitored:
            return self.update(pet_id, is_monitored=True)
        return pet

    def update(self, pet_id: int, **fields: Any) -> Pet:
        allowed = {"name", "birthday", "coat_color", "photo_path", "is_monitored"}
        unknown = set(fields) - allowed
        if unknown:
            raise ValueError(f"Unknown pet fields: {sorted(unknown)}")
        with self._lock:
            pet = self._pets[pet_id]
            if fields.get("is_monitored"):
                for other in list(self._pets.values()):
                    if other.user_id == pet.user_id and other.pet_id != pet_id and other.is_monitored:
                        self._pets[other.pet_id] = replace(other, is_monitored=False)
            pet = replace(pet, **fields)
            self._pets[pet_id] = pet
            return pet

    def soft_delete(self, pet_id: int) -> None:
        with self._lock:
            pet = self._pets[pet_id]
            self._pets[pet_id] = replace(pet, deleted_at=datetime.now(UTC), is_monitored=False)

    def save_photo(self, pet_id: int, data: bytes, content_type: str) -> str:
        self._photos[pet_id] = (data, content_type)
        path = f"memory://pets/{pet_id}/photo"
        self.update(pet_id, photo_path=path)
        return path

    def load_photo(self, pet_id: int) -> tuple[bytes, str] | None:
        return self._photos.get(pet_id)


class MockActivityTypeRepo(ActivityTypeRepo):
    def __init__(self, types: list[ActivityType]) -> None:
        self._types = sorted(types, key=lambda t: t.id)

    def list_enabled(self) -> list[ActivityType]:
        return [t for t in self._types if t.enabled]

    def list_all(self) -> list[ActivityType]:
        return list(self._types)


def _before(ts: datetime, item_id: int, after: Keyset | None) -> bool:
    """True if (ts, id) comes after the cursor in newest-first order."""
    if after is None:
        return True
    return (ts, item_id) < after


class MockSessionRepo(SessionRepo):
    def __init__(self, sessions: list[Session]) -> None:
        # Newest first, then by id.
        self._newest_first = sorted(sessions, key=lambda s: (s.start_ts, s.session_id), reverse=True)
        self._by_id = {s.session_id: s for s in sessions}

    def list(self, pet_id, start=None, end=None, type_ids=None, min_duration_s=None,
             limit=50, after=None) -> SessionPage:
        wanted = set(type_ids) if type_ids else None
        out: list[Session] = []
        for s in self._newest_first:
            if s.pet_id != pet_id:
                continue
            if start is not None and s.start_ts < start:
                continue
            if end is not None and s.start_ts >= end:
                continue
            if wanted is not None and s.type_id not in wanted:
                continue
            if min_duration_s is not None and s.duration_s < min_duration_s:
                continue
            if not _before(s.start_ts, s.session_id, after):
                continue
            out.append(s)
            if len(out) > limit:
                break
        return SessionPage(items=out[:limit], has_more=len(out) > limit)

    def list_overlapping(self, pet_id, start, end, type_ids=None) -> list[Session]:
        wanted = set(type_ids) if type_ids else None
        hits = [
            s for s in self._newest_first
            if s.pet_id == pet_id
            and s.start_ts < end
            and s.end_ts > start
            and (wanted is None or s.type_id in wanted)
        ]
        hits.reverse()
        return hits

    def get(self, session_id: int) -> Session | None:
        return self._by_id.get(session_id)


class MockDecisionRepo(DecisionRepo):
    def __init__(self, decisions: list[Decision]) -> None:
        self._newest_first = sorted(decisions, key=lambda d: (d.ts, d.decision_id), reverse=True)
        self._by_session = {
            d.outcome.session_id: d for d in decisions if d.outcome and d.outcome.session_id
        }

    def list(self, pet_id, start=None, end=None, decision: DecisionKind | None = None,
             limit=50, after=None) -> DecisionPage:
        out: list[Decision] = []
        for d in self._newest_first:
            if d.pet_id != pet_id:
                continue
            if start is not None and d.ts < start:
                continue
            if end is not None and d.ts >= end:
                continue
            if decision is not None and d.decision != decision:
                continue
            if not _before(d.ts, d.decision_id, after):
                continue
            out.append(d)
            if len(out) > limit:
                break
        return DecisionPage(items=out[:limit], has_more=len(out) > limit)

    def list_range(self, pet_id, start, end) -> list[Decision]:
        hits = [d for d in self._newest_first if d.pet_id == pet_id and start <= d.ts < end]
        hits.reverse()
        return hits

    def get_for_session(self, session_id: int) -> Decision | None:
        return self._by_session.get(session_id)


class MockSettingsRepo(SettingsRepo):
    def __init__(self, settings: list[Setting]) -> None:
        self._settings = {s.key: s for s in settings}
        self._lock = threading.Lock()

    def get_all(self, scope: SettingScope | None = None) -> list[Setting]:
        return [s for s in self._settings.values() if scope is None or s.scope == scope]

    def get(self, key: str) -> Setting | None:
        return self._settings.get(key)

    def update(self, values: dict[str, Any]) -> list[Setting]:
        with self._lock:
            updated = []
            for key, value in values.items():
                setting = replace(self._settings[key], value=deepcopy(value))
                self._settings[key] = setting
                updated.append(setting)
            return updated


class MockHealthRepo(HealthRepo):
    def is_writable(self) -> bool:
        return True


# --------------------------------------------------------------------------- loading


def build_mock_repositories(
    data_dir: Path,
    *,
    seed: int = 42,
    days: int = 90,
    tz_name: str = "America/New_York",
    now: datetime | None = None,
) -> Repositories:
    types = [ActivityType(**t) for t in json.loads((data_dir / "activity_types.json").read_text())]

    people = json.loads((data_dir / "users.json").read_text())
    users = [
        User(u["user_id"], u["username"], _parse_ts(u["created_at"])) for u in people["users"]
    ]
    pets = [
        Pet(
            pet_id=p["pet_id"],
            user_id=p["user_id"],
            name=p["name"],
            birthday=date.fromisoformat(p["birthday"]) if p.get("birthday") else None,
            coat_color=p.get("coat_color"),
            photo_path=p.get("photo_path"),
            is_monitored=bool(p.get("is_monitored")),
        )
        for p in people["pets"]
    ]

    settings = [
        Setting(
            key=s["key"],
            value=deepcopy(s.get("value", s["default"])),
            scope=s["scope"],
            default=s["default"],
            allowed=s.get("allowed", {}),
            description=s.get("description", ""),
        )
        for s in json.loads((data_dir / "settings.json").read_text())
    ]

    monitored = next((p.pet_id for p in pets if p.is_monitored), None)
    generated = seed_module.generate(
        activity_types=[t for t in types if t.enabled],
        pet_ids=[p.pet_id for p in pets],
        monitored_pet_id=monitored,
        days=days,
        seed=seed,
        tz_name=tz_name,
        now=now,
    )

    return Repositories(
        users=MockUserRepo(users),
        pets=MockPetRepo(pets),
        activity_types=MockActivityTypeRepo(types),
        sessions=MockSessionRepo(generated.sessions),
        decisions=MockDecisionRepo(generated.decisions),
        settings=MockSettingsRepo(settings),
        health=MockHealthRepo(),
    )
