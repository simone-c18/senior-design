"""Paging cursors: the (timestamp, id) of a page's last item, encoded as a string."""

from __future__ import annotations

import base64
import json
from datetime import datetime

from app.db.repositories.base import Keyset
from app.errors import validation
from app.services.timeutil import ensure_utc

DEFAULT_LIMIT = 50
MAX_LIMIT = 500


def encode_cursor(ts: datetime, item_id: int) -> str:
    raw = json.dumps([ts.isoformat(), item_id], separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def decode_cursor(cursor: str | None) -> Keyset | None:
    if not cursor:
        return None
    try:
        padded = cursor + "=" * (-len(cursor) % 4)
        ts_raw, item_id = json.loads(base64.urlsafe_b64decode(padded.encode()))
        return ensure_utc(datetime.fromisoformat(ts_raw)), int(item_id)
    except Exception:
        raise validation("invalid_cursor", "Cursor is malformed or expired", {"cursor": cursor})
