"""Swiggy MCP authentication: OAuth 2.1 with PKCE and dynamic client registration.

Follows Swiggy's Builders Club "Authenticate" page:
  1. register a client at POST /auth/register (RFC 7591, no application needed)
  2. send the student to GET /auth/authorize (PKCE S256) and sign in with phone + OTP
  3. receive ?code=...&state=... on the redirect URI and POST /auth/token
  4. call the MCP server with Authorization: Bearer <access_token>

Tokens are stored in data/swiggy_auth.json on this machine only. Do not share or commit that file.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import secrets
import time
import urllib.parse
from typing import Optional

import httpx

from config import AUTH_PATH, MCP_BASE, REDIRECT_URI

TIMEOUT = 20.0


class AuthError(RuntimeError):
    pass


# ---------------------------------------------------------------- storage
def _load() -> dict:
    try:
        return json.loads(AUTH_PATH.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def _save(data: dict) -> None:
    AUTH_PATH.write_text(json.dumps(data, indent=2))
    try:
        os.chmod(AUTH_PATH, 0o600)
    except OSError:
        pass


def clear() -> None:
    data = _load()
    data.pop("token", None)
    data.pop("pending", None)
    _save(data)


# ---------------------------------------------------------------- discovery and registration
def _metadata() -> dict:
    try:
        r = httpx.get(f"{MCP_BASE}/.well-known/oauth-authorization-server", timeout=TIMEOUT)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return {}


def _endpoint(meta: dict, key: str, default_path: str) -> str:
    return meta.get(key) or f"{MCP_BASE}{default_path}"


def register_client(redirect_uri: str = REDIRECT_URI) -> str:
    data = _load()
    client = data.get("client") or {}
    if client.get("client_id") and client.get("redirect_uri") == redirect_uri:
        return client["client_id"]
    meta = _metadata()
    url = _endpoint(meta, "registration_endpoint", "/auth/register")
    body = {
        "client_name": "Campus Fuel prototype",
        "redirect_uris": [redirect_uri],
        "grant_types": ["authorization_code", "refresh_token"],
        "response_types": ["code"],
        "token_endpoint_auth_method": "none",
        "scope": "mcp:tools",
    }
    r = httpx.post(url, json=body, timeout=TIMEOUT)
    if r.status_code >= 400:
        raise AuthError(f"Client registration failed ({r.status_code}): {r.text[:300]}")
    cid = r.json().get("client_id")
    if not cid:
        raise AuthError("Client registration returned no client_id.")
    data["client"] = {"client_id": cid, "redirect_uri": redirect_uri}
    _save(data)
    return cid


# ---------------------------------------------------------------- authorization code + PKCE
def begin_auth(redirect_uri: str = REDIRECT_URI) -> str:
    """Return the Swiggy sign-in URL. The PKCE verifier is kept on disk because the
    redirect back to Streamlit starts a fresh browser session."""
    client_id = register_client(redirect_uri)
    meta = _metadata()
    verifier = secrets.token_urlsafe(48)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    state = secrets.token_urlsafe(16)
    data = _load()
    data["pending"] = {"state": state, "verifier": verifier, "redirect_uri": redirect_uri, "ts": time.time()}
    _save(data)
    params = {
        "response_type": "code",
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "code_challenge": challenge,
        "code_challenge_method": "S256",
        "state": state,
        "scope": "mcp:tools",
    }
    return _endpoint(meta, "authorization_endpoint", "/auth/authorize") + "?" + urllib.parse.urlencode(params)


def finish_auth(code: str, state: str) -> None:
    data = _load()
    pending = data.get("pending") or {}
    if not pending or pending.get("state") != state:
        raise AuthError("Sign-in state did not match. Start the connection again from Home.")
    if time.time() - pending.get("ts", 0) > 600:
        raise AuthError("The sign-in attempt expired. Start the connection again from Home.")
    meta = _metadata()
    body = {
        "grant_type": "authorization_code",
        "code": code,
        "code_verifier": pending["verifier"],
        "redirect_uri": pending["redirect_uri"],
        "client_id": (data.get("client") or {}).get("client_id", ""),
    }
    r = httpx.post(_endpoint(meta, "token_endpoint", "/auth/token"), json=body, timeout=TIMEOUT)
    if r.status_code >= 400:
        raise AuthError(f"Token exchange failed ({r.status_code}): {r.text[:300]}")
    _store_token(r.json())
    data = _load()
    data.pop("pending", None)
    _save(data)


def _store_token(tok: dict) -> None:
    access = tok.get("access_token")
    if not access:
        raise AuthError("Swiggy returned no access token.")
    data = _load()
    data["token"] = {
        "access_token": access,
        "refresh_token": tok.get("refresh_token"),
        "expires_at": time.time() + float(tok.get("expires_in") or 432000),
        "scope": tok.get("scope", ""),
    }
    _save(data)


def save_manual_token(access_token: str, expires_in: float = 432000) -> None:
    """Fallback: paste a bearer token you obtained elsewhere (for example from mcp-remote)."""
    _store_token({"access_token": access_token.strip(), "expires_in": expires_in})


# ---------------------------------------------------------------- refresh and status
def refresh() -> bool:
    tok = _load().get("token") or {}
    rt = tok.get("refresh_token")
    if not rt:
        return False
    meta = _metadata()
    try:
        r = httpx.post(_endpoint(meta, "token_endpoint", "/auth/token"),
                       json={"grant_type": "refresh_token", "refresh_token": rt}, timeout=TIMEOUT)
    except Exception:
        return False
    if r.status_code >= 400:
        return False
    body = r.json()
    body.setdefault("refresh_token", body.get("access_token"))  # Swiggy rotates the refresh token
    _store_token(body)
    return True


def get_access_token() -> Optional[str]:
    tok = _load().get("token") or {}
    if not tok.get("access_token"):
        return None
    if tok.get("expires_at", 0) - time.time() < 60:
        if not refresh():
            return None
        tok = _load().get("token") or {}
    return tok.get("access_token")


def refresh_if_possible() -> bool:
    return refresh()


def status() -> dict:
    tok = _load().get("token") or {}
    if not tok.get("access_token"):
        return {"connected": False, "expires_in": 0}
    left = tok.get("expires_at", 0) - time.time()
    return {"connected": left > 0 or bool(tok.get("refresh_token")), "expires_in": max(left, 0)}
