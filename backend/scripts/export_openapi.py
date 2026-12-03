"""Write the API contract to backend/openapi.json.

Run from backend/:  python -m scripts.export_openapi
Frontend types:     npx openapi-typescript ../backend/openapi.json -o src/api/types.ts
"""

from __future__ import annotations

import json
from pathlib import Path

from app.main import create_app

OUT = Path(__file__).resolve().parent.parent / "openapi.json"


def main() -> None:
    spec = create_app().openapi()
    OUT.write_text(json.dumps(spec, indent=2) + "\n")
    print(f"wrote {OUT} ({len(spec['paths'])} paths)")


if __name__ == "__main__":
    main()
