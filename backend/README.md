# Cat-A-Log backend: dashboard API

FastAPI service that feeds the dashboard pages (Overview, Trends, Account, Play & Toy,
Calendar, Settings). It follows *Cat-A-Log — Dashboard API Plan* (Nov 30, 2026).

## Run it

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload          # http://localhost:8000/docs
python -m pytest -q                    # 56 tests, no database or hardware needed
```

Log in with the seeded user: `POST /api/v1/auth/login {"username": "catowner"}`.
The response sets an HttpOnly cookie and also returns a `token` for `Authorization: Bearer`.

The mock backend generates 90 days of sessions and toy decisions for two cats
(Miso, monitored; Tofu), ending at the moment the server starts.

## Layout

```
app/
  main.py               app factory, routers under /api/v1, serves frontend/dist if built
  config.py             env config (CATALOG_DATA_BACKEND=mock|db, CATALOG_TEAM_MODE, ...)
  errors.py             one error body: {"error": {"code", "message", "details"}}
  schemas/              Pydantic request/response models (the contract)
  api/                  one router per page area; deps.py = auth, pet scoping, common params
  services/             calendar math, tz handling, cursors, settings validation
  db/repositories/base.py   repository interfaces + record types  <-- hand-off to the DB owner
  db/mock/              in-memory implementation + seed generator
  live/state.py         in-memory tracker/camera state the ingest pipeline writes to
mock_data/              JSON fixtures (activity types, users/pets, settings) + placeholder frames
openapi.json            exported contract for the frontend (python -m scripts.export_openapi)
```

## Endpoint status

| Phase | Endpoint | Status |
|---|---|---|
| 1 | `POST /auth/register`, `/auth/login`, `/auth/logout`, `GET /auth/me` | done |
| 1 | `GET/POST /pets`, `GET/PATCH/DELETE /pets/{id}`, `GET/POST /pets/{id}/photo` | done |
| 1 | `GET /activity-types`, `GET/PATCH /settings`, `GET /system/health` | done |
| 2 | `GET /activity/sessions`, `/activity/sessions/{id}`, `/activity/sessions/{id}/frame` | done |
| 2 | `GET /calendar/day`, `/calendar/month`, `/calendar/year` | done |
| 4 | `GET /toy/decisions`, `GET /status` | done (status reads `LiveState`; idle until ingest exists) |
| 3 | `GET /stats/summary`, `/stats/heatmap`, `/stats/by-weekday`, `/stats/timeseries`, `/insights/alerts` | 501, contract only |
| 4 | `GET /toy/summary`, `/toy/engagement`, `/system/metrics`, `WS /ws/dashboard` | 501 / not started |
| 5 | `POST /toy/activate` | 501, stretch |

Stub endpoints return `501 not_implemented` with their response model declared, so they
already appear in `openapi.json` and the frontend can mock them.

## Conventions

- Timestamps are UTC ISO 8601 (`...Z`). Durations are integer seconds.
- Common params on data endpoints: `pet_id` (defaults to the monitored pet), `from`
  (inclusive), `to` (exclusive), `activity_type` (repeatable, id or key), `tz` (IANA;
  defaults to the household `timezone` setting).
- Paging: `limit` (default 50, max 500) + opaque `cursor`; responses carry `next_cursor`.
- Calendar days are local days, so DST days are 23 or 25 hours. Sessions crossing
  midnight are clipped for totals and timeline, returned whole in `sessions`.
- "Active time" is every activity type except `resting` (`services/calendar.py`, `REST_TYPE_KEYS`).
- Settings ranges live with each setting in the store (`allowed`), and PATCH checks them
  on every write. Team keys need `CATALOG_TEAM_MODE=1`.

## For the database owner

Implement the classes in `app/db/repositories/base.py` against SQLite and return a
`Repositories` bundle from `app/db/factory.py` when `DATA_BACKEND=db`. Then add `"sqlite"`
to the `impl` fixture in `tests/test_repository_contract.py`, so the same checks run on
both implementations. The module docstring lists the rules (UTC, stored `duration_s`,
newest-first keyset order, 0–1 confidence).

## Choices made where the plan left questions open

- **Passwords:** none; username login only, as the ERD has it.
- **Register:** returns the same body as login and sets the cookie, so the Account page
  can go straight to adding pets.
- **`/system/health` is unauthenticated** so systemd checks and the offline banner can
  call it before login. Every other non-auth route needs a login.
- **Activity classes:** the four MVP types; `drinks` in the summary contract is nullable
  until eating and drinking are split.
- **Delayed vs ignored:** stored as team settings (`toy_observation_window_s` = 60,
  `toy_engaged_within_s` = 15) for the response monitor to use.
- **Household time zone** added as an owner setting (`timezone`), used as the default `tz`.
