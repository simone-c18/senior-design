"""Activity types, session history and live status."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Query
from fastapi.responses import FileResponse

from app.api.common import AUTH_ERRORS, READ_ERRORS
from app.api.deps import Cfg, Common, CurrentUser, Live, Repos, Types, owned_pet
from app.errors import not_found
from app.schemas import ActivityTypeOut, SessionDetailOut, SessionPageOut, StatusOut
from app.services.pagination import DEFAULT_LIMIT, MAX_LIMIT, decode_cursor, encode_cursor
from app.services.presenters import decision_out, session_out

router = APIRouter(tags=["activity"])


@router.get("/activity-types", response_model=list[ActivityTypeOut], responses=AUTH_ERRORS)
def list_activity_types(repos: Repos, _: CurrentUser):
    """Enabled activity types with their labels and colors."""
    return [ActivityTypeOut(id=t.id, key=t.key, label=t.label, color=t.color)
            for t in repos.activity_types.list_enabled()]


@router.get("/status", response_model=StatusOut, responses=AUTH_ERRORS)
def get_status(repos: Repos, user: CurrentUser, live: Live, types: Types, cfg: Cfg):
    """What the cat is doing right now."""
    snap = live.tracker
    pet_id = snap.pet_id
    if pet_id is None:
        pets = repos.pets.list_by_user(user.user_id)
        pet_id = next((p.pet_id for p in pets if p.is_monitored), None)
    elapsed = (
        int((datetime.now(timezone.utc) - snap.started_ts).total_seconds())
        if snap.started_ts else None
    )
    return StatusOut(
        pet_id=pet_id,
        tracker_state=snap.tracker_state,
        activity_type=types.out(snap.type_id) if snap.type_id is not None else None,
        started_ts=snap.started_ts,
        elapsed_s=elapsed,
        in_play_area=snap.in_play_area,
        camera="online" if live.camera_online(cfg.camera_offline_after_s) else "offline",
        last_message_ts=live.last_message_ts,
    )


@router.get("/activity/sessions", response_model=SessionPageOut, responses=READ_ERRORS)
def list_sessions(
    repos: Repos,
    scope: Common,
    types: Types,
    limit: Annotated[int, Query(ge=1, le=MAX_LIMIT)] = DEFAULT_LIMIT,
    cursor: Annotated[str | None, Query(description="next_cursor from the previous page")] = None,
    min_duration_s: Annotated[int | None, Query(ge=0)] = None,
):
    """Finished sessions, newest first, filtered by start time."""
    page = repos.sessions.list(
        scope.pet.pet_id,
        start=scope.start,
        end=scope.end,
        type_ids=scope.type_ids,
        min_duration_s=min_duration_s,
        limit=limit,
        after=decode_cursor(cursor),
    )
    last = page.items[-1] if page.items else None
    return SessionPageOut(
        items=[session_out(s, types) for s in page.items],
        next_cursor=encode_cursor(last.start_ts, last.session_id) if page.has_more and last else None,
    )


def _owned_session(repos, user, session_id: int):
    s = repos.sessions.get(session_id)
    if s is None:
        raise not_found("Session", {"session_id": session_id})
    pet = repos.pets.get(s.pet_id, include_deleted=True)
    if pet is None or pet.user_id != user.user_id:
        raise not_found("Session", {"session_id": session_id})
    return s


@router.get("/activity/sessions/{session_id}", response_model=SessionDetailOut, responses=READ_ERRORS)
def get_session(session_id: int, repos: Repos, user: CurrentUser, types: Types):
    """One session plus the toy decision that triggered it, if any."""
    s = _owned_session(repos, user, session_id)
    decision = repos.decisions.get_for_session(session_id)
    return SessionDetailOut(
        **session_out(s, types).model_dump(),
        toy_decision=decision_out(decision) if decision else None,
    )


@router.get("/activity/sessions/{session_id}/frame", response_class=FileResponse,
            responses={200: {"content": {"image/png": {}}}, **READ_ERRORS})
def get_session_frame(session_id: int, repos: Repos, user: CurrentUser, cfg: Cfg):
    """The session's PNG reference frame."""
    s = _owned_session(repos, user, session_id)
    if not s.reference_frame:
        raise not_found("Frame", {"session_id": session_id})
    root = cfg.frames_dir.resolve()
    path = (root / s.reference_frame).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise not_found("Frame", {"session_id": session_id})
    return FileResponse(path, media_type="image/png", headers={"Cache-Control": "private, max-age=86400"})
