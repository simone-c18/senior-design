"""Owner and team settings."""

from __future__ import annotations

from typing import Annotated, Literal

from fastapi import APIRouter, Query

from app.api.common import READ_ERRORS, WRITE_ERRORS
from app.api.deps import Cfg, CurrentUser, Repos
from app.errors import ApiError, validation
from app.schemas import SettingOut, SettingsOut, SettingsUpdate
from app.services.settings import validate_updates

router = APIRouter(prefix="/settings", tags=["settings"])


def _out(settings) -> SettingsOut:
    return SettingsOut(items=[SettingOut.model_validate(s) for s in settings])


@router.get("", response_model=SettingsOut, responses=READ_ERRORS)
def get_settings(repos: Repos, _: CurrentUser,
                 scope: Annotated[Literal["owner", "team"] | None, Query()] = None):
    """Current values, defaults and allowed ranges."""
    return _out(repos.settings.get_all(scope))


@router.patch("", response_model=SettingsOut,
              responses={**WRITE_ERRORS, 403: READ_ERRORS[404] | {"description": "Team setting without team mode"}})
def update_settings(body: SettingsUpdate, repos: Repos, _: CurrentUser, cfg: Cfg):
    """Change the keys sent and return all settings."""
    values = body.model_dump(exclude_unset=True)
    nulls = [k for k, v in values.items() if v is None]
    if nulls:
        raise validation("validation_error", "Request is invalid",
                         [{"loc": ["body", k], "msg": "cannot be null", "type": "null"} for k in nulls])
    if not values:
        raise ApiError(400, "empty_update", "Send at least one setting to change")
    clean = validate_updates(repos.settings, values, cfg.team_mode)
    repos.settings.update(clean)
    # TODO(phase 4): publish settings.changed on the dashboard event bus.
    return _out(repos.settings.get_all())
