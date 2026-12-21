# AGENTS.md — AI Agent Quick Guide

This repository documents the unofficial Tesla Owner API (`https://owner-api.teslamotors.com/api/1/*`) and provides a zero-dependency Python package (`src/tesla_owner_api/`).

## Source of Truth

- Machine-readable spec: `openapi.yaml` (OpenAPI 3.0.3, 173 paths, 188 operations)
- Commands: `reference/commands.md` (64 vehicle commands)
- Full catalogue: `reference/endpoints.md` (833 entries)
- Python package: `src/tesla_owner_api/` (`client.py`, `pkce.py`, `cli.py`)

## Key Rules & Gotchas

- Always list vehicles with `GET /api/1/products` (`GET /api/1/vehicles` returns HTTP `412`).
- On API v96+, include `?endpoints=location_data;drive_state;charge_state;climate_state;vehicle_state` on `vehicle_data` when reading GPS coordinates.
- Use `wake_and_wait()` before commands if a vehicle returns `HTTP 408` (asleep) or `could_not_wake_buses`.
- TPMS pressures are in `bar` (`bar_to_psi()` multiplies by `14.5037738`). Timestamps (`tpms_last_seen_pressure_time_*`, `gps_as_of`) are Unix epoch **seconds**.
- Tesla rotates `refresh_token` on refresh; keep a single host responsible for refreshing a shared token store.
- Token files live at `$TESLA_TOKENS` or `~/.config/tesla-owner-api/tokens.json` (mode `0600`). Never print or commit tokens.
- Prefer read-only telemetry (`tesla-api status`) and confirm user intent before sending side-effect commands (`door_lock`, `door_unlock`, climate, charging).
