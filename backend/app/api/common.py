"""Shared error docs for the routers, and a helper for unbuilt endpoints."""

from __future__ import annotations

from typing import NoReturn

from app.errors import ApiError
from app.schemas import ErrorResponse

_ERR = {"model": ErrorResponse}

AUTH_ERRORS = {401: {**_ERR, "description": "Not logged in"}}
READ_ERRORS = {
    **AUTH_ERRORS,
    404: {**_ERR, "description": "Not found"},
    422: {**_ERR, "description": "Invalid parameters"},
}
WRITE_ERRORS = {**READ_ERRORS, 409: {**_ERR, "description": "Conflict"}}
STUB_ERRORS = {**READ_ERRORS, 501: {**_ERR, "description": "Declared in the contract, not built yet"}}


def not_built(phase: int, endpoint: str) -> NoReturn:
    raise ApiError(
        501,
        "not_implemented",
        f"{endpoint} is part of the contract but is scheduled for phase {phase}",
        {"phase": phase},
    )
