from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import time

from fastapi import Header, HTTPException

TOKEN_TTL_SECONDS = 60 * 60 * 24 * 7


def _secret() -> str:
    return os.getenv("CONTA_SIMPLES_SECRET", "conta-simples-dev-secret")


def create_access_token(*, user_id: str, company_id: str, email: str) -> str:
    payload = {
        "user_id": user_id,
        "company_id": company_id,
        "email": email,
        "exp": int(time.time()) + TOKEN_TTL_SECONDS,
    }
    payload_json = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode()
    payload_b64 = base64.urlsafe_b64encode(payload_json).decode().rstrip("=")
    signature = hmac.new(
        _secret().encode(),
        payload_b64.encode(),
        hashlib.sha256,
    ).hexdigest()
    return f"{payload_b64}.{signature}"


def decode_access_token(token: str) -> dict[str, str]:
    try:
      payload_b64, signature = token.split(".", 1)
    except ValueError as exc:
      raise HTTPException(status_code=401, detail="Token invalido") from exc

    expected = hmac.new(
        _secret().encode(),
        payload_b64.encode(),
        hashlib.sha256,
    ).hexdigest()
    if not hmac.compare_digest(signature, expected):
        raise HTTPException(status_code=401, detail="Token invalido")

    padded = payload_b64 + "=" * (-len(payload_b64) % 4)
    payload = json.loads(base64.urlsafe_b64decode(padded.encode()))
    if int(payload["exp"]) < int(time.time()):
        raise HTTPException(status_code=401, detail="Token expirado")
    return payload


def require_auth(authorization: str | None = Header(default=None)) -> dict[str, str]:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Autenticacao obrigatoria")
    token = authorization.removeprefix("Bearer ").strip()
    return decode_access_token(token)
