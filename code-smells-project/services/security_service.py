"""Serviço de segurança (cross-cutting): hashing de senhas e tokens HMAC.

Substitui o armazenamento/comparação em texto plano e o "fake token" por:
  * hashing adaptativo com sal via `werkzeug.security` (vendido pelo Flask);
  * tokens assinedos por HMAC-SHA256 (verificação real, com expiração).
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time

from config.settings import settings
from werkzeug.security import check_password_hash, generate_password_hash


def hash_password(raw_password: str) -> str:
    """Gera um hash com sal (PBKDF2-SHA256) da senha de texto plano."""
    return generate_password_hash(raw_password, method="pbkdf2:sha256")


def verify_password(stored_hash: str, raw_password: str) -> bool:
    """Compara a senha digitada com o hash armazenado.

    Retorna False (nunca levanta) para hashes malformados/legados em texto plano.
    """
    if not stored_hash or not raw_password:
        return False
    try:
        return check_password_hash(stored_hash, raw_password)
    except (ValueError, TypeError):
        return False


def _sign(body: str) -> str:
    return hmac.new(
        settings.SECRET_KEY.encode(), body.encode(), hashlib.sha256
    ).hexdigest()


def create_token(user_id: int, tipo: str) -> str:
    """Cria um token `body.sig` assinado por HMAC-SHA256 com expiração."""
    agora = int(time.time())
    payload = {
        "sub": user_id,
        "tipo": tipo,
        "iat": agora,
        "exp": agora + settings.TOKEN_TTL_SECONDS,
    }
    body = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode()
    return f"{body}.{_sign(body)}"


def verify_token(token: str):
    """Verifica assinatura e expiração do token. Retorna o payload ou None."""
    if not token or "." not in token:
        return None
    body, _, signature = token.partition(".")
    esperado = _sign(body)
    # `compare_digest` só aceita `str` ASCII; comparar bytes mantém uma
    # assinatura não-ASCII no caminho do 401 em vez de lançar TypeError.
    if not hmac.compare_digest(esperado.encode(), signature.encode()):
        return None
    try:
        payload = json.loads(base64.urlsafe_b64decode(body.encode()))
    except (ValueError, json.JSONDecodeError):
        return None
    if payload.get("exp", 0) <= time.time():
        return None
    return payload
