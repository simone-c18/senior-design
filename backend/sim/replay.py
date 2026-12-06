"""Load sample detection JSON for manual replay once EnrichmentService is implemented.

Run from backend/: python -m sim.replay sim/scenarios/cat_near_toy.json
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path


def load_scenario(path: Path) -> list[dict]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return payload["detections"]


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -m sim.replay sim/scenarios/<scenario>.json")
    scenario_path = Path(sys.argv[1])
    detections = load_scenario(scenario_path)
    print(f"Loaded {len(detections)} simulated detections from {scenario_path}")
    print("TODO: convert each record to Detection and feed EnrichmentService.on_detection().")


if __name__ == "__main__":
    main()
