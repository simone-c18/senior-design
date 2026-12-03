"""Generates N days of realistic fake sessions and toy decisions.

Meals and play happen at normal hours and naps fill the gaps, some crossing
midnight. The same seed always gives the same data, so tests can rely on it.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from app.db.repositories.base import ActivityType, Decision, Outcome, Session

UTC = timezone.utc

ACTIVATED_REASON = ("near_toy_no_recent_play", "activated: near toy, no play in {m} minutes")
SKIP_REASONS = [
    # (code, text, weight)
    ("cooldown", "skipped: toy in cooldown", 30),
    ("played_recently", "skipped: cat played in the last {m} minutes", 25),
    ("cat_resting", "skipped: cat is resting", 20),
    ("not_in_play_area", "skipped: cat not in play area", 20),
    ("daily_limit", "skipped: daily activation limit reached", 3),
    ("toy_unreachable", "skipped: toy did not respond", 2),
]
QUIET_REASON = ("quiet_hours", "skipped: quiet hours")


@dataclass
class _Draft:
    pet_id: int
    type_key: str
    start: datetime
    end: datetime
    confidence: float
    model_version: str
    session_id: int | None = None

    def overlaps(self, other: "_Draft", pad: timedelta = timedelta(minutes=1)) -> bool:
        return self.start < other.end + pad and other.start < self.end + pad


@dataclass
class _DecisionDraft:
    pet_id: int
    ts: datetime
    decision: str
    reason_code: str
    reason_text: str
    result: str | None = None
    delay_s: float | None = None
    session: _Draft | None = None


@dataclass
class SeedResult:
    sessions: list[Session] = field(default_factory=list)
    decisions: list[Decision] = field(default_factory=list)


def generate(
    activity_types: list[ActivityType],
    pet_ids: list[int],
    monitored_pet_id: int | None,
    days: int,
    seed: int,
    tz_name: str,
    now: datetime | None = None,
) -> SeedResult:
    now = (now or datetime.now(UTC)).astimezone(UTC).replace(microsecond=0)
    tz = ZoneInfo(tz_name)
    type_ids = {t.key: t.id for t in activity_types}
    rng = random.Random(seed)

    drafts: list[_Draft] = []
    decision_drafts: list[_DecisionDraft] = []

    today_local = now.astimezone(tz).date()
    first_day = today_local - timedelta(days=days - 1)

    def local(day, hour: float) -> datetime:
        minutes = int(hour * 60)
        naive = datetime.combine(day, datetime.min.time()) + timedelta(minutes=minutes)
        return naive.replace(tzinfo=tz).astimezone(UTC)

    for pet_index, pet_id in enumerate(pet_ids):
        pet_rng = random.Random(rng.random() + pet_index)
        pet_drafts: list[_Draft] = []

        def place(d: _Draft) -> bool:
            if d.end > now or d.start >= d.end:
                return False
            if any(d.overlaps(o) for o in pet_drafts):
                return False
            pet_drafts.append(d)
            return True

        def conf() -> float:
            return round(pet_rng.uniform(0.55, 0.96), 2)

        for offset in range(days):
            day = first_day + timedelta(days=offset)
            model = "yolo11n-cat-v0.3" if offset < days * 2 // 3 else "yolo11n-cat-v0.4"

            # 1. Toy decisions (monitored pet only) and the play that follows.
            if pet_id == monitored_pet_id:
                for _ in range(pet_rng.randint(3, 8)):
                    hour = pet_rng.uniform(6.0, 23.5)
                    ts = local(day, hour)
                    if ts > now:
                        continue
                    if hour >= 22.0 or hour < 7.0:
                        code, text = QUIET_REASON
                        decision_drafts.append(_DecisionDraft(pet_id, ts, "skipped", code, text))
                        continue
                    if pet_rng.random() < 0.55:
                        code, text = ACTIVATED_REASON
                        dd = _DecisionDraft(
                            pet_id, ts, "activated", code,
                            text.format(m=pet_rng.choice([35, 45, 60, 90])),
                        )
                        roll = pet_rng.random()
                        if roll < 0.6:
                            dd.result, dd.delay_s = "engaged", float(pet_rng.randint(2, 14))
                        elif roll < 0.8:
                            dd.result, dd.delay_s = "delayed", float(pet_rng.randint(16, 55))
                        else:
                            dd.result, dd.delay_s = "ignored", None
                        if dd.delay_s is not None:
                            start = ts + timedelta(seconds=dd.delay_s)
                            play = _Draft(
                                pet_id, "toy_interaction", start,
                                start + timedelta(minutes=pet_rng.uniform(1.5, 9)),
                                conf(), model,
                            )
                            if place(play):
                                dd.session = play
                            else:
                                dd.result, dd.delay_s = "ignored", None
                        if ts + timedelta(seconds=60) > now:
                            dd.result, dd.delay_s, dd.session = None, None, None  # too recent to have an outcome
                        decision_drafts.append(dd)
                    else:
                        code, text, _ = pet_rng.choices(
                            SKIP_REASONS, weights=[w for *_, w in SKIP_REASONS]
                        )[0]
                        decision_drafts.append(
                            _DecisionDraft(
                                pet_id, ts, "skipped", code,
                                text.format(m=pet_rng.choice([10, 15, 20, 30])),
                            )
                        )

            # 2. Meals at feeding times, plus short drinks.
            for base in (7.0, 12.5, 18.0, 21.5):
                if pet_rng.random() < 0.9:
                    start = local(day, base + pet_rng.uniform(-0.7, 0.7))
                    place(_Draft(pet_id, "eating_drinking", start,
                                 start + timedelta(minutes=pet_rng.uniform(2, 8)), conf(), model))
            for _ in range(pet_rng.randint(2, 4)):
                start = local(day, pet_rng.uniform(6, 23))
                place(_Draft(pet_id, "eating_drinking", start,
                             start + timedelta(minutes=pet_rng.uniform(0.7, 3)), conf(), model))

            # 3. Free play, mostly in the evening.
            for _ in range(pet_rng.randint(2, 4)):
                hour = pet_rng.choice([pet_rng.uniform(8, 12), pet_rng.uniform(17, 22.5),
                                       pet_rng.uniform(17, 22.5)])
                start = local(day, hour)
                place(_Draft(pet_id, "playing", start,
                             start + timedelta(minutes=pet_rng.uniform(4, 22)), conf(), model))

        # 4. Naps fill the gaps.
        pet_drafts.sort(key=lambda d: d.start)
        window_start = local(first_day, 0)
        cursor = window_start
        naps: list[_Draft] = []
        for d in pet_drafts + [None]:
            gap_end = d.start if d is not None else now
            gap = gap_end - cursor
            if gap > timedelta(minutes=40):
                lead = timedelta(minutes=pet_rng.uniform(5, 20))
                tail = timedelta(minutes=pet_rng.uniform(5, 20))
                start, end = cursor + lead, gap_end - tail
                if end - start > timedelta(minutes=15) and end <= now:
                    model = "yolo11n-cat-v0.4" if start.astimezone(tz).date() >= first_day + timedelta(days=days * 2 // 3) else "yolo11n-cat-v0.3"
                    naps.append(_Draft(pet_id, "resting", start, end,
                                       round(pet_rng.uniform(0.7, 0.97), 2), model))
            if d is not None:
                cursor = max(cursor, d.end)
        pet_drafts.extend(naps)
        drafts.extend(pet_drafts)

    # Number ids in start-time order.
    for d in drafts:
        d.start, d.end = d.start.replace(microsecond=0), d.end.replace(microsecond=0)
    drafts.sort(key=lambda d: (d.start, d.pet_id))
    sessions: list[Session] = []
    for i, d in enumerate(drafts, start=1):
        d.session_id = i
        sessions.append(Session(
            session_id=i,
            pet_id=d.pet_id,
            type_id=type_ids[d.type_key],
            start_ts=d.start,
            end_ts=d.end,
            duration_s=int((d.end - d.start).total_seconds()),
            confidence=d.confidence,
            reference_frame=f"frames/{d.type_key}.png",
            model_version=d.model_version,
        ))

    for dd in decision_drafts:
        dd.ts = dd.ts.replace(microsecond=0)
    decision_drafts.sort(key=lambda d: d.ts)
    decisions = [
        Decision(
            decision_id=i,
            pet_id=dd.pet_id,
            ts=dd.ts,
            decision=dd.decision,  # type: ignore[arg-type]
            reason_code=dd.reason_code,
            reason_text=dd.reason_text,
            outcome=(
                Outcome(
                    result=dd.result,  # type: ignore[arg-type]
                    response_delay_s=dd.delay_s,
                    session_id=dd.session.session_id if dd.session else None,
                )
                if dd.result
                else None
            ),
        )
        for i, dd in enumerate(decision_drafts, start=1)
    ]
    return SeedResult(sessions=sessions, decisions=decisions)
