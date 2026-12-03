"""Convert database records into API responses."""

from __future__ import annotations

from app.db.repositories.base import ActivityType, ActivityTypeRepo, Decision, Pet, Session
from app.schemas import ActivityTypeOut, DecisionOut, OutcomeOut, PetOut, SessionOut

API_PREFIX = "/api/v1"
UNKNOWN_COLOR = "#9CA3AF"


class TypeLookup:
    """Looks up activity types by id. Unknown ids get a placeholder."""

    def __init__(self, types: list[ActivityType]) -> None:
        self._by_id = {t.id: t for t in types}
        self._by_key = {t.key: t for t in types}

    @classmethod
    def load(cls, repo: ActivityTypeRepo) -> "TypeLookup":
        return cls(repo.list_all())

    def out(self, type_id: int) -> ActivityTypeOut:
        t = self._by_id.get(type_id)
        if t is None:
            return ActivityTypeOut(id=type_id, key=f"unknown_{type_id}", label="Unknown", color=UNKNOWN_COLOR)
        return ActivityTypeOut(id=t.id, key=t.key, label=t.label, color=t.color)

    def key(self, type_id: int) -> str:
        return self.out(type_id).key

    def by_key(self, key: str) -> ActivityType | None:
        return self._by_key.get(key)

    def by_id(self, type_id: int) -> ActivityType | None:
        return self._by_id.get(type_id)


def session_out(s: Session, types: TypeLookup) -> SessionOut:
    return SessionOut(
        session_id=s.session_id,
        pet_id=s.pet_id,
        activity_type=types.out(s.type_id),
        start_ts=s.start_ts,
        end_ts=s.end_ts,
        duration_s=s.duration_s,
        confidence_avg=s.confidence,
        reference_frame_url=(
            f"{API_PREFIX}/activity/sessions/{s.session_id}/frame" if s.reference_frame else None
        ),
        model_version=s.model_version,
    )


def decision_out(d: Decision) -> DecisionOut:
    return DecisionOut(
        decision_id=d.decision_id,
        pet_id=d.pet_id,
        ts=d.ts,
        decision=d.decision,
        reason_code=d.reason_code,
        reason_text=d.reason_text,
        outcome=(
            OutcomeOut(
                result=d.outcome.result,
                response_delay_s=d.outcome.response_delay_s,
                session_id=d.outcome.session_id,
            )
            if d.outcome
            else None
        ),
    )


def pet_out(p: Pet) -> PetOut:
    return PetOut(
        pet_id=p.pet_id,
        name=p.name,
        birthday=p.birthday,
        coat_color=p.coat_color,
        photo_url=f"{API_PREFIX}/pets/{p.pet_id}/photo" if p.photo_path else None,
        is_monitored=p.is_monitored,
    )
