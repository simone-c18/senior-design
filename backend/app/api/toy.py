"""Play & Toy page (Fig. 5)."""

from __future__ import annotations

from typing import Annotated, Literal

from fastapi import APIRouter, Query

from app.api.common import READ_ERRORS, STUB_ERRORS, not_built
from app.api.deps import Common, CurrentUser, Repos
from app.schemas import DecisionOut, DecisionPageOut, ToyEngagementOut, ToySummaryOut
from app.services.pagination import DEFAULT_LIMIT, MAX_LIMIT, decode_cursor, encode_cursor
from app.services.presenters import decision_out

router = APIRouter(prefix="/toy", tags=["toy"])


@router.get("/decisions", response_model=DecisionPageOut, responses=READ_ERRORS)
def list_decisions(
    repos: Repos,
    scope: Common,
    decision: Annotated[Literal["activated", "skipped"] | None, Query()] = None,
    limit: Annotated[int, Query(ge=1, le=MAX_LIMIT)] = DEFAULT_LIMIT,
    cursor: Annotated[str | None, Query()] = None,
):
    """Paginated decision log, newest first, with reasons and outcomes."""
    page = repos.decisions.list(
        scope.pet.pet_id, start=scope.start, end=scope.end, decision=decision,
        limit=limit, after=decode_cursor(cursor),
    )
    last = page.items[-1] if page.items else None
    return DecisionPageOut(
        items=[decision_out(d) for d in page.items],
        next_cursor=encode_cursor(last.ts, last.decision_id) if page.has_more and last else None,
    )


@router.get("/summary", response_model=ToySummaryOut, responses=STUB_ERRORS)
def toy_summary(scope: Common, days: Annotated[Literal[7, 30, 90], Query()] = 7):
    """Activations, engagement rate, average play length and sessions/day. **Phase 4.**"""
    not_built(4, "GET /toy/summary")


@router.get("/engagement", response_model=ToyEngagementOut, responses=STUB_ERRORS)
def toy_engagement(scope: Common):
    """Response breakdown, engagement by time of day, play sessions per day. **Phase 4.**"""
    not_built(4, "GET /toy/engagement")


@router.post("/activate", response_model=DecisionOut, responses=STUB_ERRORS)
def toy_activate(_: CurrentUser):
    """Turn the toy on manually (stretch goal). **Phase 5.**"""
    not_built(5, "POST /toy/activate")
