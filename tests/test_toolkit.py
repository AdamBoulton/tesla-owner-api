import io
import json
import os
import stat
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

import yaml

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))

from tesla_owner_api import bar_to_psi, client, pkce  # noqa: E402
from tesla_owner_api.cli import _summarize_vehicle_data, build_parser  # noqa: E402


class _FakeResp:
    def __init__(self, status: int, body: dict):
        self.status = status
        self._raw = json.dumps(body).encode("utf-8")

    def read(self) -> bytes:
        return self._raw

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class TestTeslaOwnerApi(unittest.TestCase):
    def test_bar_to_psi(self):
        self.assertEqual(bar_to_psi(2.9), 42.1)
        self.assertIsNone(bar_to_psi(None))

    def test_save_tokens_atomic_0600(self):
        with tempfile.TemporaryDirectory() as td:
            tok_file = Path(td) / "nested" / "tokens.json"
            with mock.patch.dict(os.environ, {"TESLA_TOKENS": str(tok_file)}):
                client.save_tokens({"access_token": "abc", "refresh_token": "xyz"})
                self.assertTrue(tok_file.exists())
                if os.name == "posix":
                    self.assertEqual(stat.S_IMODE(tok_file.stat().st_mode), 0o600)
                self.assertEqual(client.load_tokens()["access_token"], "abc")

    def test_request_auto_refreshes_once_on_401(self):
        auth_headers = []

        def fake_urlopen(req, timeout=60):
            auth_headers.append(req.headers.get("Authorization"))
            if len(auth_headers) == 1:
                raise urllib.error.HTTPError(
                    req.full_url, 401, "Unauthorized", hdrs=None, fp=io.BytesIO(b'{"error":"expired"}')
                )
            return _FakeResp(200, {"response": [{"id": 1234567890123456}]})

        with mock.patch.object(client.urllib.request, "urlopen", side_effect=fake_urlopen):
            with mock.patch.object(
                client, "refresh_tokens", return_value={"access_token": "new", "refresh_token": "ref"}
            ) as m_ref:
                st, data = client.request(
                    "GET", "/api/1/products", tokens={"access_token": "old", "refresh_token": "ref"}
                )
        self.assertEqual(st, 200)
        self.assertEqual(m_ref.call_count, 1)
        self.assertEqual(auth_headers, ["Bearer old", "Bearer new"])
        self.assertEqual(data["response"][0]["id"], 1234567890123456)

    def test_wake_and_wait_handles_408(self):
        seq = [
            (408, {"error": "asleep"}),
            (200, {"response": {"state": "waking"}}),
            (408, {"error": "asleep"}),
            (200, {"response": {"state": "online"}}),
        ]
        with mock.patch.object(client, "request", side_effect=seq) as m_req:
            with mock.patch.object(client.time, "sleep"):
                st, data = client.wake_and_wait("1234567890123456", timeout_s=10, poll_interval_s=0)
        self.assertEqual(st, 200)
        self.assertEqual(data["response"]["state"], "online")
        self.assertEqual(m_req.call_args_list[1].args[:2], ("POST", "/api/1/vehicles/1234567890123456/wake_up"))

    def test_pkce_flow_helpers(self):
        verifier, challenge = pkce.generate_pkce()
        self.assertGreaterEqual(len(verifier), 43)
        self.assertNotEqual(verifier, challenge)
        url = pkce.build_authorize_url(challenge, "state123")
        self.assertIn("client_id=ownerapi", url)
        self.assertIn("code_challenge_method=S256", url)
        self.assertEqual(pkce.extract_code("tesla://auth/callback?code=CODE99&state=state123"), "CODE99")

    def test_cli_summary_and_parser(self):
        parser = build_parser()
        args = parser.parse_args(["status", "--location", "--wake"])
        self.assertTrue(args.location)
        self.assertTrue(args.wake)
        summary = _summarize_vehicle_data(
            {
                "response": {
                    "id": 1234567890123456,
                    "state": "online",
                    "charge_state": {"battery_level": 75, "ideal_battery_range": 210.44},
                    "vehicle_state": {"locked": True, "tpms_pressure_fl": 2.9, "tpms_rcp_front_value": 2.9},
                    "drive_state": {"latitude": 51.5, "longitude": -0.1, "shift_state": "P"},
                    "climate_state": {"is_climate_on": False, "inside_temp": 18.0},
                }
            },
            include_location=True,
        )
        self.assertEqual(summary["battery_pct"], 75)
        self.assertEqual(summary["tpms_psi"]["fl"], 42.1)
        self.assertEqual(summary["latitude"], 51.5)

    def test_openapi_valid_and_clean(self):
        spec = yaml.safe_load((REPO / "openapi.yaml").read_text(encoding="utf-8"))
        self.assertEqual(spec["openapi"], "3.0.3")
        self.assertEqual(len(spec["paths"]), 173)
        for key in ("Envelope", "Product", "CommandResult", "VehicleDataResponse"):
            self.assertIn(key, spec["components"]["schemas"])


if __name__ == "__main__":
    unittest.main()
