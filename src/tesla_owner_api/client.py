"""Minimal, zero-dependency Tesla Owner API HTTP client.

Features:
- Atomic mode-0600 token storage (never writes world-readable secrets)
- Optional process-level thread lock to prevent concurrent refresh_token races
- Automatic single retry on HTTP 401 via OAuth2 refresh_token
- wake_and_wait() helper that polls vehicle_data through HTTP 408 deep sleep
- Helper utilities for bar -> PSI TPMS conversion and API v96 ?endpoints= support
"""

from __future__ import annotations

import json
import os
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

BASE_URL = "https://owner-api.teslamotors.com"
TOKEN_URL = "https://auth.tesla.com/oauth2/v3/token"
CLIENT_ID = "ownerapi"
USER_AGENT = "TeslaApp/4.63.0"
BAR_TO_PSI = 14.5037738
DEFAULT_ENDPOINTS = "location_data;drive_state;charge_state;climate_state;vehicle_state"

_token_lock = threading.Lock()


def bar_to_psi(bar: float | None) -> float | None:
    """Convert TPMS pressure in bar to PSI (rounded to 1 decimal place)."""
    if bar is None:
        return None
    return round(float(bar) * BAR_TO_PSI, 1)


def token_path() -> str:
    """Return the active token JSON path ($TESLA_TOKENS or ~/.config/tesla-owner-api/tokens.json)."""
    return os.path.expanduser(
        os.environ.get("TESLA_TOKENS", "~/.config/tesla-owner-api/tokens.json")
    )


def load_tokens() -> dict[str, Any]:
    """Load OAuth2 tokens from token_path()."""
    with open(token_path(), encoding="utf-8") as handle:
        return json.load(handle)


def save_tokens(tokens: dict[str, Any]) -> None:
    """Write token JSON atomically with mode 0600 (parent dir 0700)."""
    target = Path(token_path())
    target.parent.mkdir(parents=True, exist_ok=True)
    if os.name == "posix":
        os.chmod(target.parent, 0o700)
    fd, tmp_name = tempfile.mkstemp(
        prefix=f".{target.name}.",
        suffix=".tmp",
        dir=str(target.parent),
    )
    try:
        if os.name == "posix":
            os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(tokens, handle, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, target)
        if os.name == "posix":
            os.chmod(target, 0o600)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def refresh_tokens(tokens: dict[str, Any]) -> dict[str, Any]:
    """Refresh access_token using refresh_token and persist the rotated token pair atomically."""
    if not tokens.get("refresh_token"):
        raise RuntimeError("Missing refresh_token in token store")
    data = urllib.parse.urlencode(
        {
            "grant_type": "refresh_token",
            "client_id": CLIENT_ID,
            "refresh_token": tokens["refresh_token"],
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        TOKEN_URL,
        data=data,
        headers={"Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        refreshed = json.loads(resp.read().decode("utf-8"))
    if "access_token" not in refreshed:
        raise RuntimeError(f"Token refresh failed: {sorted(refreshed.keys())}")
    updated = dict(tokens)
    updated["access_token"] = refreshed["access_token"]
    if refreshed.get("refresh_token"):
        updated["refresh_token"] = refreshed["refresh_token"]
    if refreshed.get("id_token"):
        updated["id_token"] = refreshed["id_token"]
    save_tokens(updated)
    return updated


def request(
    method: str,
    path: str,
    body: dict[str, Any] | None = None,
    tokens: dict[str, Any] | None = None,
    timeout: int = 60,
) -> tuple[int, dict[str, Any]]:
    """Call a Tesla Owner API endpoint. Auto-refreshes once on HTTP 401."""
    with _token_lock:
        active_tokens = dict(tokens) if tokens is not None else load_tokens()
    method_upper = method.upper()
    headers = {
        "Authorization": f"Bearer {active_tokens['access_token']}",
        "Accept": "application/json",
        "User-Agent": USER_AGENT,
    }
    encoded_body = None
    if body is not None:
        encoded_body = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    url = BASE_URL + path if path.startswith("/") else path

    for attempt in (0, 1):
        req = urllib.request.Request(url, data=encoded_body, headers=headers, method=method_upper)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read()
                return resp.status, json.loads(raw or b"{}")
        except urllib.error.HTTPError as exc:
            if exc.code == 401 and attempt == 0:
                with _token_lock:
                    active_tokens = refresh_tokens(active_tokens)
                headers["Authorization"] = f"Bearer {active_tokens['access_token']}"
                continue
            raw = exc.read()
            try:
                return exc.code, json.loads(raw)
            except Exception:
                return exc.code, {"raw": raw.decode("utf-8", errors="replace")}

    raise RuntimeError("Unexpected retry termination")


def wake_and_wait(
    vehicle_id: str | int,
    timeout_s: int = 45,
    poll_interval_s: float = 3.0,
) -> tuple[int, dict[str, Any]]:
    """Wake a sleeping vehicle and poll vehicle_data through HTTP 408 responses."""
    qs = urllib.parse.urlencode({"endpoints": DEFAULT_ENDPOINTS})
    path = f"/api/1/vehicles/{vehicle_id}/vehicle_data?{qs}"
    st, data = request("GET", path)
    if st != 408:
        return st, data
    request("POST", f"/api/1/vehicles/{vehicle_id}/wake_up", {})
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        time.sleep(poll_interval_s)
        st, data = request("GET", path)
        if st != 408:
            return st, data
    return st, data
