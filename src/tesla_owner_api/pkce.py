"""Interactive OAuth2 PKCE S256 login helper for the Tesla Owner API.

Does NOT prompt for or store your Tesla password. Prints the official
auth.tesla.com authorize URL for browser login (with MFA) and exchanges the
pasted `tesla://auth/callback?code=...` redirect into a mode-0600 token JSON.
"""

from __future__ import annotations

import base64
import hashlib
import json
import secrets
import sys
import urllib.parse
import urllib.request
from typing import Any

from .client import CLIENT_ID, TOKEN_URL, save_tokens, token_path

AUTH_URL = "https://auth.tesla.com/oauth2/v3/authorize"
REDIRECT_URI = "tesla://auth/callback"
SCOPES = "openid email offline_access phone"


def generate_pkce() -> tuple[str, str]:
    """Generate a PKCE (code_verifier, code_challenge) S256 pair."""
    verifier = base64.urlsafe_b64encode(secrets.token_bytes(64)).rstrip(b"=").decode("ascii")
    challenge = (
        base64.urlsafe_b64encode(hashlib.sha256(verifier.encode("ascii")).digest())
        .rstrip(b"=")
        .decode("ascii")
    )
    return verifier, challenge


def build_authorize_url(challenge: str, state: str) -> str:
    """Build the Tesla OAuth2 PKCE authorize URL."""
    params = {
        "client_id": CLIENT_ID,
        "code_challenge": challenge,
        "code_challenge_method": "S256",
        "redirect_uri": REDIRECT_URI,
        "response_type": "code",
        "scope": SCOPES,
        "state": state,
        "prompt": "login",
    }
    return f"{AUTH_URL}?{urllib.parse.urlencode(params)}"


def extract_code(redirect_or_code: str) -> str:
    """Extract the `code` parameter from a pasted callback URL or return the raw code."""
    text = redirect_or_code.strip()
    if "code=" in text:
        parsed = urllib.parse.urlparse(text)
        qs = urllib.parse.parse_qs(parsed.query)
        if qs.get("code"):
            return qs["code"][0]
    return text


def exchange_code(code: str, verifier: str) -> dict[str, Any]:
    """Exchange an authorization code and PKCE verifier for OAuth2 tokens."""
    data = urllib.parse.urlencode(
        {
            "grant_type": "authorization_code",
            "client_id": CLIENT_ID,
            "code": code,
            "code_verifier": verifier,
            "redirect_uri": REDIRECT_URI,
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        TOKEN_URL,
        data=data,
        headers={"Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def run_interactive_login() -> int:
    verifier, challenge = generate_pkce()
    state = secrets.token_urlsafe(16)
    print("1. Open this URL in your browser and sign in (including MFA):")
    print(build_authorize_url(challenge, state))
    print(
        "\n2. Copy the final redirect URL (tesla://auth/callback?code=...) and paste it below:"
    )
    raw = input("> ").strip()
    if not raw:
        print("Aborted: no authorization code provided.", file=sys.stderr)
        return 1
    code = extract_code(raw)
    tokens = exchange_code(code, verifier)
    if "access_token" not in tokens:
        print(f"Token exchange failed: {sorted(tokens.keys())}", file=sys.stderr)
        return 1
    tokens["issuer"] = "https://auth.tesla.com/oauth2/v3"
    save_tokens(tokens)
    print(
        f"Saved mode-0600 token file to {token_path()} "
        f"(keys: {', '.join(sorted(tokens.keys()))})"
    )
    return 0
