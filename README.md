<p align="center">
  <img src="assets/banner.jpg" alt="Tesla Owner API Banner" width="100%" />
</p>

<p align="center">
  <img src="assets/logo.svg" alt="Tesla Owner API Logo" width="64" height="64" />
</p>

<h1 align="center">Tesla Owner API</h1>

<p align="center">
  Unofficial OpenAPI 3.0.3 specification, endpoint catalogue, and zero-dependency Python CLI for the Tesla Owner API (<code>api/1/*</code>).
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-38bdf8.svg" /></a>
  <img alt="OpenAPI 3.0.3" src="https://img.shields.io/badge/OpenAPI-3.0.3-22d3ee.svg" />
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-0ea5e9.svg" />
  <img alt="Zero Dependencies" src="https://img.shields.io/badge/runtime%20deps-0-10b981.svg" />
  <a href="https://pypi.org/project/tesla-owner-api/"><img alt="PyPI" src="https://img.shields.io/pypi/v/tesla-owner-api.svg" /></a>
</p>

> **Disclaimer:** Unofficial, community-maintained documentation and tooling. Not affiliated with, endorsed by, or sponsored by Tesla, Inc. All example identifiers (`5YJSA1E26HF000001`, `1234567890123456`, `My Tesla`) are synthetic placeholders.

> **Read the write-up:** [How this was reverse-engineered from the Android app](https://adamboulton.github.io/tesla-owner-api/writeup.html) · [Live Swagger UI](https://adamboulton.github.io/tesla-owner-api/swagger.html)

## What This API Can Do & Who It Is For

This project gives you everything needed to talk directly to Tesla's Owner API (`api/1/*`) using your own account: a full **OpenAPI 3.0.3 specification**, an **interactive Swagger UI**, a **catalogue of real-world API quirks**, and a **zero-dependency Python client and CLI** (`tesla-api`).

### Example things you can build or automate

- **Live telemetry & monitoring:** Check battery percentage, rated range, charging rate/ETA, lock and door/window/trunk/frunk closure state, odometer, software version, and per-wheel tyre pressures (auto-converted from bar to PSI).
- **Smart climate & preconditioning:** Wake the car, set cabin temperatures, turn on climate/defrost, and toggle heated seats or steering wheel before you leave (great for calendar- or weather-driven routines).
- **Remote access & security checks:** Lock or unlock doors, vent or close windows, pop the trunk/frunk, flash lights, honk the horn, enable Sentry Mode, or run nightly checks for unlocked doors, open closures, low battery, or tyre pressure drift.
- **Charging automation:** Open or close the charge port, start or stop charging, adjust charge limits (e.g. 80% daily vs 100% road trips), and schedule off-peak charging.
- **Location & navigation:** Fetch GPS coordinates (with API v96 `?endpoints=` handling built in) and push street addresses or coordinates straight to the car's sat-nav from your phone, desktop, or script.
- **Energy products:** List linked solar and Powerwall products alongside your vehicles and integrate them with home-energy dashboards.

### Who it is for

- **Tesla owners** who want a simple, scriptable CLI to check or control their car without installing bloated third-party apps.
- **Home-automation builders** (Home Assistant, cron jobs, webhooks) looking for reliable telemetry, lock/tyre alerts, and charging/climate automation.
- **Developers & API integrators** who want an accurate OpenAPI 3.0.3 spec, typed schemas, and documented v96 gotchas (`?endpoints=`, deep-sleep `408` retries, refresh-token rotation) to generate clients in any language.
- **AI agent authors** who want clean, tool-friendly JSON outputs, safe read/write boundaries, and PKCE authentication that never asks for or stores a user's password.

## Highlights

- **OpenAPI 3.0.3 Spec (`openapi.yaml`):** 173 paths / 188 operations covering every `api/1/*` endpoint (including all 64 vehicle commands, typed request/response schemas for the top 15 commands, `Product`, `VehicleDataResponse`, `CommandResult`, and the API v96 `?endpoints=` parameter).
- **Zero-Dependency Python Package & CLI (`tesla-api`):** Pure standard-library client (`src/tesla_owner_api/`) with atomic mode-`0600` token persistence, thread-locked `HTTP 401` auto-refresh, and `HTTP 408` wake-and-wait retries.
- **Interactive PKCE Login Helper (`tesla-api login`):** Generates the official `auth.tesla.com` PKCE S256 URL and exchanges your pasted callback redirect into a mode-`0600` token JSON. Never handles or stores passwords.
- **Pinned Swagger UI (`swagger.html`):** Browse and test every endpoint locally with `swagger-ui-dist@5.36.0`.
- **Verified Live API Gotchas:** Documents real-world API v96 quirks (`?endpoints=` for GPS, deep sleep `408` / `could_not_wake_buses`, `refresh_token` rotation, bar-to-PSI conversion, and Unix-second timestamps).

## Repository Layout

| Path | Description |
|---|---|
| `openapi.yaml` | OpenAPI 3.0.3 specification (173 paths / 188 operations) |
| `swagger.html` | Local Swagger UI viewer (pinned `swagger-ui-dist@5.36.0`) |
| `src/tesla_owner_api/` | Zero-dependency Python package (`client.py`, `pkce.py`, `cli.py`) |
| `reference/commands.md` | All 64 vehicle commands with plain-English descriptions |
| `reference/endpoints.md` | Full 833-entry catalogue (incl. untested mobile BFF entries) |
| `data/ownerapi_endpoints.json` | Raw endpoint catalogue derived from Tesla Android app v4.63 |
| `examples/` | Fully sanitized sample payloads (`products.sample.json`, `vehicle_data.sample.json`) |
| `assets/` | Original SVG logo (`logo.svg`) and README hero banner (`banner.jpg`) |
| `tests/` | Unit & OpenAPI validation tests (stdlib `unittest`) |

## Quickstart

### 1. Install

```bash
# From PyPI:
pip install tesla-owner-api

# Direct from GitHub (no clone required):
pip install git+https://github.com/AdamBoulton/tesla-owner-api.git

# Or from a local clone:
pip install .
# Editable for development:
pip install -e .
```

> **Using with an AI agent?** Point your agent at this repository and have it read [`AGENTS.md`](AGENTS.md) first for the source-of-truth files, API v96 gotchas, token safety rules, and read/write confirmation guidelines.

### 2. Authenticate (OAuth2 PKCE S256)

```bash
tesla-api login
```

This prints the official `https://auth.tesla.com/oauth2/v3/authorize` URL (`client_id=ownerapi`, `redirect_uri=tesla://auth/callback`, `scope=openid email offline_access phone`). Complete sign-in (and MFA) in your browser, then paste the redirected `tesla://auth/callback?code=...` URL back into the prompt. Tokens are saved atomically with mode `0600` to `~/.config/tesla-owner-api/tokens.json` (override with `$TESLA_TOKENS`).

> **Token Lifetime & Rotation Warning:** Access tokens last **~8 hours** and auto-refresh on `HTTP 401`. Refresh tokens last **~90 days** and **rotate on refresh** — if multiple machines or agents share the same token file independently, one refreshing can invalidate the older copy on the others. Keep a single host responsible for refreshing.

### 3. Use the CLI

```bash
# List vehicles and energy products
tesla-api products

# Read-only telemetry summary (battery, range, lock, temps, TPMS in PSI)
tesla-api status

# Include GPS coordinates (automatically passes API v96 ?endpoints=location_data;...)
tesla-api status --location

# Wake a sleeping vehicle (retries through HTTP 408)
tesla-api wake

# Temperature-aware cabin preconditioning (dry run first!)
tesla-api precondition --dry-run
tesla-api precondition --temp 21.0

# Raw GET / POST / command calls
tesla-api get /api/1/users/me
tesla-api command door_lock '{}'
```

### 4. Use as a Python Library

```python
from tesla_owner_api import bar_to_psi, request, wake_and_wait

status, products = request("GET", "/api/1/products")
vehicle_id = products["response"][0]["id"]

status, data = wake_and_wait(vehicle_id)
vs = data["response"]["vehicle_state"]
print("Locked:", vs["locked"], "| FL PSI:", bar_to_psi(vs["tpms_pressure_fl"]))
```

### 5. Local Swagger UI

```bash
python -m http.server 8000
# Open http://localhost:8000/swagger.html
```

## Verified Live API Gotchas

- **Use `/api/1/products` instead of `/api/1/vehicles`:** `GET /api/1/vehicles` returns HTTP `412` (`"Endpoint is only available on fleetapi"`).
- **GPS Requires `?endpoints=` (API v96+):** `GET /api/1/vehicles/{id}/vehicle_data` omits `latitude` and `longitude` unless you pass `?endpoints=location_data;drive_state;charge_state;climate_state;vehicle_state`.
- **Deep Sleep `HTTP 408` & `could_not_wake_buses`:** Sleeping cars return `HTTP 408` for ~5-25s after `POST /wake_up`, and online cars can occasionally return `{"result": false, "reason": "could_not_wake_buses"}` until CAN buses wake. Always use `wake_and_wait()`.
- **Units & Timestamps:** TPMS fields (`tpms_pressure_*`, `tpms_rcp_*`) are in **bar** (`* 14.5037738` = PSI). `tpms_last_seen_pressure_time_*` and `gps_as_of` are **Unix epoch seconds** (not milliseconds).
- **Known 404s:** `GET /api/1/messages`, `/api/1/messages/count`, and `/api/1/subscriptions` returned `404` on live accounts.

## Safety Guidelines

- Never print, log, or commit `*tokens*.json` or bearer/refresh tokens.
- Prefer read-only calls (`products`, `status`) and `--dry-run` before invoking real vehicle commands.
- Poll gently and cache `vehicle_data` to avoid draining the vehicle battery.

## Development & Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), and [SECURITY.md](SECURITY.md).

```bash
python -m py_compile src/tesla_owner_api/*.py
python -m unittest discover -s tests -v
```

## License

[MIT](LICENSE)
