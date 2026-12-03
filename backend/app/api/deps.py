"""Shared FastAPI dependencies: repositories, auth, pet scoping, common params."""

from __future__ import annotations

import secrets
import threading
from dataclasses import dataclass
from datetime import datetime
from typing import Annotated
from zoneinfo import ZoneInfo

from fastapi import Depends, Query, Request

from app.config import Config
from app.db.repositories.base import Pet, Repositories, User
from app.errors import ApiError, not_found, validation
from app.live.state import LiveState
from app.services.presenters import TypeLookup
from app.services.timeutil import ensure_utc, resolve_tz


def get_repos(request: Request) -> Repositories:
    return request.app.state.repos


def get_config(request: Request) -> Config:
    return request.app.state.config


def get_live(request: Request) -> LiveState:
    return request.app.state.live


Repos = Annotated[Repositories, Depends(get_repos)]
Cfg = Annotated[Config, Depends(get_config)]
Live = Annotated[LiveState, Depends(get_live)]


# --------------------------------------------------------------------------- auth


class TokenStore:
    """Login tokens, kept in memory. Restarting the server logs everyone out."""

    def __init__(self) -> None:
        self._tokens: dict[str, int] = {}
        self._lock = threading.Lock()

    def issue(self, user_id: int) -> str:
        token = secrets.token_urlsafe(32)
        with self._lock:
            self._tokens[token] = user_id
        return token

    def resolve(self, token: str) -> int | None:
        return self._tokens.get(token)

    def revoke(self, token: str) -> None:
        with self._lock:
            self._tokens.pop(token, None)


def request_token(request: Request) -> str | None:
    auth = request.headers.get("authorization", "")
    if auth.lower().startswith("bearer "):
        return auth[7:].strip() or None
    return request.cookies.get(request.app.state.config.session_cookie_name)


def current_user(request: Request, repos: Repos) -> User:
    token = request_token(request)
    user_id = request.app.state.tokens.resolve(token) if token else None
    user = repos.users.get(user_id) if user_id is not None else None
    if user is None:
        raise ApiError(401, "unauthorized", "Log in first", None)
    return user


CurrentUser = Annotated[User, Depends(current_user)]


def owned_pet(repos: Repositories, user: User, pet_id: int | None) -> Pet:
    """The requested pet, or the user's monitored pet when pet_id is omitted."""
    if pet_id is None:
        pets = repos.pets.list_by_user(user.user_id)
        pet = next((p for p in pets if p.is_monitored), pets[0] if pets else None)
        if pet is None:
            raise ApiError(404, "no_pet", "Add a pet first", None)
        return pet
    pet = repos.pets.get(pet_id, include_deleted=True)
    if pet is None or pet.user_id != user.user_id:
        raise not_found("Pet", {"pet_id": pet_id})
    return pet


def get_types(repos: Repos) -> TypeLookup:
    return TypeLookup.load(repos.activity_types)


Types = Annotated[TypeLookup, Depends(get_types)]


# --------------------------------------------------------------------------- common params


@dataclass
class Scope:
    """Common query parameters: pet, time range, activity filter and time zone."""

    pet: Pet
    start: datetime | None
    end: datetime | None
    type_ids: list[int] | None
    tz: ZoneInfo


def _default_tz(repos: Repositories) -> str:
    setting = repos.settings.get("timezone")
    return setting.value if setting and setting.value else "UTC"


def common_params(
    repos: Repos,
    user: CurrentUser,
    types: Types,
    pet_id: Annotated[int | None, Query(description="Defaults to the monitored pet.")] = None,
    from_: Annotated[datetime | None, Query(alias="from", description="Inclusive, ISO 8601 (UTC if no offset).")] = None,
    to: Annotated[datetime | None, Query(description="Exclusive, ISO 8601 (UTC if no offset).")] = None,
    activity_type: Annotated[
        list[str] | None, Query(description="Repeatable; activity-type id or key.")
    ] = None,
    tz: Annotated[str | None, Query(description="IANA zone for day/hour bucketing; defaults to the household setting.")] = None,
) -> Scope:
    start = ensure_utc(from_) if from_ else None
    end = ensure_utc(to) if to else None
    if start and end and start >= end:
        raise validation("invalid_range", "'from' must be before 'to'", {"from": start, "to": end})

    type_ids: list[int] | None = None
    if activity_type:
        type_ids, unknown = [], []
        for raw in activity_type:
            t = types.by_id(int(raw)) if raw.isdigit() else types.by_key(raw)
            if t is None:
                unknown.append(raw)
            elif t.id not in type_ids:
                type_ids.append(t.id)
        if unknown:
            raise validation("unknown_activity_type", "Unknown activity type", {"activity_type": unknown})

    return Scope(
        pet=owned_pet(repos, user, pet_id),
        start=start,
        end=end,
        type_ids=type_ids,
        tz=resolve_tz(tz or _default_tz(repos)),
    )


Common = Annotated[Scope, Depends(common_params)]
