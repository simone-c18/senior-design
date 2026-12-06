from datetime import datetime, timezone

import pytest

from app.enrichment.contracts import ActivityLabel, Detection


def test_detection_accepts_timezone_aware_timestamp():
    detection = Detection(
        captured_at=datetime(2026, 12, 1, tzinfo=timezone.utc),
        activity=ActivityLabel.PLAYING,
        confidence=0.8,
        near_toy=False,
    )
    assert detection.activity is ActivityLabel.PLAYING


def test_detection_rejects_naive_timestamp():
    with pytest.raises(ValueError, match="timezone-aware"):
        Detection(
            captured_at=datetime(2026, 12, 1),
            activity=ActivityLabel.PLAYING,
            confidence=0.8,
            near_toy=False,
        )


def test_detection_rejects_confidence_outside_zero_to_one():
    with pytest.raises(ValueError, match="between 0 and 1"):
        Detection(
            captured_at=datetime(2026, 12, 1, tzinfo=timezone.utc),
            activity=ActivityLabel.PLAYING,
            confidence=1.2,
            near_toy=False,
        )
