"""Checks new setting values against the allowed range stored with each setting."""

from __future__ import annotations

from typing import Any

from app.db.repositories.base import Setting, SettingsRepo
from app.errors import ApiError, validation
from app.services.timeutil import is_valid_tz


def _range_error(key: str, value: Any, allowed: dict[str, Any]) -> dict:
    return {"loc": ["body", key], "msg": f"must be between {allowed.get('min')} and {allowed.get('max')}",
            "type": "out_of_range", "value": value, "allowed": allowed}


def validate_updates(repo: SettingsRepo, values: dict[str, Any], team_mode: bool) -> dict[str, Any]:
    errors: list[dict] = []
    team_keys: list[str] = []
    clean: dict[str, Any] = {}

    for key, value in values.items():
        setting: Setting | None = repo.get(key)
        if setting is None:
            errors.append({"loc": ["body", key], "msg": "unknown setting", "type": "unknown_setting"})
            continue
        if setting.scope == "team" and not team_mode:
            team_keys.append(key)
            continue

        allowed = setting.allowed or {}
        if isinstance(value, list):
            lo, hi = allowed.get("min", float("-inf")), allowed.get("max", float("inf"))
            if any(not (lo <= v <= hi) for v in value):
                errors.append(_range_error(key, value, allowed))
                continue
            if key == "play_area" and not (value[0] < value[2] and value[1] < value[3]):
                errors.append({"loc": ["body", key], "msg": "expected [x1, y1, x2, y2] with x1 < x2 and y1 < y2",
                               "type": "invalid_region", "value": value})
                continue
        elif isinstance(value, (int, float)):
            if ("min" in allowed and value < allowed["min"]) or ("max" in allowed and value > allowed["max"]):
                errors.append(_range_error(key, value, allowed))
                continue
        elif allowed.get("format") == "IANA" and not is_valid_tz(value):
            errors.append({"loc": ["body", key], "msg": "unknown IANA time zone", "type": "invalid_timezone",
                           "value": value})
            continue
        clean[key] = value

    if team_keys:
        raise ApiError(403, "team_setting_locked",
                       "Team settings can only be changed in team mode", {"keys": team_keys})
    if errors:
        raise validation("validation_error", "Request is invalid", errors)
    return clean
