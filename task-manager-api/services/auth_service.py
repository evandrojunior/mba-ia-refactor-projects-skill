"""Security service: password hashing and token generation/verification."""
import hmac
import hashlib
from config.settings import settings


def generate_token(user_id: int) -> str:
    """Generate an HMAC-signed token for a user."""
    secret = settings.SECRET_KEY.encode()
    message = f"user:{user_id}".encode()
    signature = hmac.new(secret, message, hashlib.sha256).hexdigest()
    return f"{user_id}:{signature}"


def verify_token(token: str):
    """Verify a token and return the user_id or None."""
    if not token:
        return None
    parts = token.split(":")
    if len(parts) != 2:
        return None
    user_id_str, signature = parts
    try:
        user_id = int(user_id_str)
    except ValueError:
        return None
    expected = hmac.new(
        settings.SECRET_KEY.encode(),
        f"user:{user_id}".encode(),
        hashlib.sha256,
    ).hexdigest()
    if hmac.compare_digest(signature, expected):
        return user_id
    return None
