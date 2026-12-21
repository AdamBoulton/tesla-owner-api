"""Command-line interface for the Tesla Owner API toolkit."""

from __future__ import annotations

import argparse
import json
import sys
import urllib.parse
from typing import Any

from .client import DEFAULT_ENDPOINTS, bar_to_psi, request, wake_and_wait
from .pkce import run_interactive_login


def _primary_vehicle() -> dict[str, Any]:
    st, data = request("GET", "/api/1/products")
    if st >= 400:
        raise RuntimeError(f"GET /api/1/products failed (HTTP {st}): {data}")
    items = [p for p in (data.get("response") or []) if p.get("vin") or p.get("vehicle_id")]
    if not items:
        raise RuntimeError("No Tesla vehicles found on account.")
    return items[0]


def _summarize_vehicle_data(vdata: dict[str, Any], include_location: bool = False) -> dict[str, Any]:
    r = vdata.get("response") or {}
    cs = r.get("charge_state") or {}
    cl = r.get("climate_state") or {}
    vs = r.get("vehicle_state") or {}
    ds = r.get("drive_state") or {}
    tpms = {
        w: bar_to_psi(vs.get(f"tpms_pressure_{w}"))
        for w in ("fl", "fr", "rl", "rr")
        if vs.get(f"tpms_pressure_{w}") is not None
    }
    summary: dict[str, Any] = {
        "id": r.get("id"),
        "state": r.get("state"),
        "battery_pct": cs.get("battery_level"),
        "usable_battery_pct": cs.get("usable_battery_level"),
        "charge_limit_pct": cs.get("charge_limit_soc"),
        "ideal_range_mi": (
            round(float(cs["ideal_battery_range"]), 1)
            if cs.get("ideal_battery_range") is not None
            else None
        ),
        "charging_state": cs.get("charging_state"),
        "locked": vs.get("locked"),
        "sentry_mode": vs.get("sentry_mode"),
        "odometer_mi": (
            round(float(vs["odometer"]), 1) if vs.get("odometer") is not None else None
        ),
        "software_version": vs.get("car_version"),
        "inside_temp_c": cl.get("inside_temp"),
        "outside_temp_c": cl.get("outside_temp"),
        "climate_on": cl.get("is_climate_on"),
        "driver_temp_setting": cl.get("driver_temp_setting"),
        "steering_wheel_heater": cl.get("steering_wheel_heater"),
        "seat_heater_left": cl.get("seat_heater_left"),
        "shift_state": ds.get("shift_state"),
        "tpms_psi": tpms,
        "tpms_rcp_front_psi": bar_to_psi(vs.get("tpms_rcp_front_value")),
        "tpms_rcp_rear_psi": bar_to_psi(vs.get("tpms_rcp_rear_value")),
    }
    if include_location:
        summary["latitude"] = ds.get("latitude")
        summary["longitude"] = ds.get("longitude")
        summary["gps_as_of"] = ds.get("gps_as_of")
    return summary


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tesla-api",
        description="Unofficial Tesla Owner API CLI (OAuth2 PKCE, OpenAPI 3.0.3)",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("login", help="Run interactive OAuth2 PKCE S256 browser login")
    sub.add_parser("products", help="List vehicles and energy products on the account")

    p_status = sub.add_parser("status", help="Show a summarized vehicle telemetry snapshot")
    p_status.add_argument("vehicle_id", nargs="?", help="Vehicle id or VIN (defaults to first vehicle)")
    p_status.add_argument("--location", action="store_true", help="Include GPS latitude/longitude")
    p_status.add_argument("--wake", action="store_true", help="Wake sleeping vehicle first (HTTP 408 retry)")

    p_wake = sub.add_parser("wake", help="Wake a sleeping vehicle and wait until online")
    p_wake.add_argument("vehicle_id", nargs="?", help="Vehicle id or VIN (defaults to first vehicle)")

    p_precon = sub.add_parser("precondition", help="Set ambient-appropriate cabin temperature and start HVAC")
    p_precon.add_argument("--temp", type=float, default=None, help="Explicit target temp in Celsius")
    p_precon.add_argument("--dry-run", action="store_true", help="Print planned commands without sending")

    p_get = sub.add_parser("get", help="Send a raw GET request to an /api/1/... path")
    p_get.add_argument("path")

    p_post = sub.add_parser("post", help="Send a raw POST request to an /api/1/... path")
    p_post.add_argument("path")
    p_post.add_argument("body", nargs="?", default="{}")

    p_cmd = sub.add_parser("command", help="Send a vehicle command action")
    p_cmd.add_argument("action")
    p_cmd.add_argument("body", nargs="?", default="{}")
    p_cmd.add_argument("--vehicle-id", default=None)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.cmd == "login":
        return run_interactive_login()

    if args.cmd == "products":
        st, data = request("GET", "/api/1/products")
        print(json.dumps(data, indent=2))
        return 0 if st < 400 else 1

    if args.cmd == "wake":
        vid = args.vehicle_id or str(_primary_vehicle()["id"])
        st, data = wake_and_wait(vid)
        print(json.dumps({"http": st, "state": (data.get("response") or {}).get("state")}, indent=2))
        return 0 if st < 400 else 1

    if args.cmd == "status":
        vid = args.vehicle_id or str(_primary_vehicle()["id"])
        if args.wake:
            st, data = wake_and_wait(vid)
        else:
            qs = urllib.parse.urlencode({"endpoints": DEFAULT_ENDPOINTS})
            st, data = request("GET", f"/api/1/vehicles/{vid}/vehicle_data?{qs}")
        if st >= 400:
            print(json.dumps({"http": st, "error": data}, indent=2))
            return 1
        print(json.dumps(_summarize_vehicle_data(data, include_location=args.location), indent=2))
        return 0

    if args.cmd == "precondition":
        vid = str(_primary_vehicle()["id"])
        st, data = request("GET", f"/api/1/vehicles/{vid}/vehicle_data?{urllib.parse.urlencode({'endpoints': DEFAULT_ENDPOINTS})}")
        if st >= 400:
            print(json.dumps({"http": st, "error": data}, indent=2))
            return 1
        cl = (data.get("response") or {}).get("climate_state") or {}
        ref = cl.get("outside_temp") if cl.get("outside_temp") is not None else cl.get("inside_temp")
        if args.temp is not None:
            target = args.temp
        elif ref is not None and ref >= 23.0:
            target = 19.5
        elif ref is not None and ref >= 17.0:
            target = 20.5
        elif ref is not None and ref >= 8.0:
            target = 21.0
        else:
            target = 21.5
        actions = [
            ("set_temps", {"driver_temp": target, "passenger_temp": target}),
            ("auto_conditioning_start", {}),
        ]
        if ref is not None and ref <= 10.0:
            actions.append(("remote_steering_wheel_heater_request", {"on": True}))
            actions.append(("remote_seat_heater_request", {"heater": 0, "level": 2 if ref <= 5.0 else 1}))
        if args.dry_run:
            print(json.dumps({"dry_run": True, "target_temp_c": target, "actions": actions}, indent=2))
            return 0
        results = []
        for act, body in actions:
            ast, adata = request("POST", f"/api/1/vehicles/{vid}/command/{act}", body)
            results.append({"action": act, "http": ast, "response": adata.get("response")})
        print(json.dumps({"ok": all(r["http"] < 400 for r in results), "results": results}, indent=2))
        return 0

    if args.cmd == "get":
        st, data = request("GET", args.path)
        print(json.dumps(data, indent=2))
        return 0 if st < 400 else 1

    if args.cmd == "post":
        st, data = request("POST", args.path, json.loads(args.body))
        print(json.dumps(data, indent=2))
        return 0 if st < 400 else 1

    if args.cmd == "command":
        vid = args.vehicle_id or str(_primary_vehicle()["id"])
        st, data = request("POST", f"/api/1/vehicles/{vid}/command/{args.action}", json.loads(args.body))
        print(json.dumps(data, indent=2))
        return 0 if st < 400 else 1

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
