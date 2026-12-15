"""Security service: issuance and verification of signed auth tokens.

Tokens are HMAC-SHA256 signatures over a base64url JSON payload carrying
identity (`sub`), `role`, issued-at (`iat`) and expiry (`exp`), signed with the
`SECRET_KEY` read from the environment. There is no static shared token and no
fixed default secret: the signature is compared in constant time and the token
is rejected as soon as the clock reaches `exp`.
"""
import base64
import hashlib
import hmac
import json
import time

from config.settings import settings


def _sign(body: str) -> str:
    return hmac.new(
        settings.SECRET_KEY.encode(), body.encode(), hashlib.sha256
    ).hexdigest()


def create_token(user_id: int, role: str) -> str:
    """Create a `body.signature` token with identity, role and expiry."""
    now = int(time.time())
    payload = {
        "sub": user_id,
        "role": role,
        "iat": now,
        "exp": now + settings.TOKEN_TTL_SECONDS,
    }
    body = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode()
    return f"{body}.{_sign(body)}"


def verify_token(token: str):
    """Verify signature and expiry of a token. Returns the payload or None."""
    if not token or "." not in token:
        return None
    body, _, signature = token.partition(".")
    # `compare_digest` only accepts ASCII `str`; comparing bytes keeps a
    # non-ASCII signature on the 401 path instead of raising TypeError.
    if not hmac.compare_digest(_sign(body).encode(), signature.encode()):
        return None
    try:
        payload = json.loads(base64.urlsafe_b64decode(body.encode()))
    except (ValueError, TypeError, json.JSONDecodeError):
        return None
    if not isinstance(payload, dict):
        return None
    expires_at = payload.get("exp")
    if not isinstance(expires_at, (int, float)) or isinstance(expires_at, bool):
        return None
    # `exp` is the instant the token stops being valid: reject once reached.
    if expires_at <= time.time():
        return None
    return payload