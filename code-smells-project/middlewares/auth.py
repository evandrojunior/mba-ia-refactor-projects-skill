"""Guardas de autenticação/autorização.

Implementam a verificação REAL de token (HMAC) e o controle de rola `admin`
para rotas sensíveis, eliminando a vulnerabilidade de "rotas admin destrutivas
sem autenticação".
"""
from __future__ import annotations

from functools import wraps

from flask import g, request

from middlewares.errors import ForbiddenError, UnauthorizedError
from services import security_service


def _token_from_request():
    header = request.headers.get("Authorization", "")
    if header.lower().startswith("bearer "):
        return header[7:].strip()
    return None


def current_user():
    token = _token_from_request()
    if not token:
        return None
    return security_service.verify_token(token)


def require_auth(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        payload = current_user()
        if not payload:
            raise UnauthorizedError("Autenticação necessária")
        g.current_user = payload
        return f(*args, **kwargs)

    return wrapper


def require_admin(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        payload = current_user()
        if not payload:
            raise UnauthorizedError("Autenticação necessária")
        if payload.get("tipo") != "admin":
            raise ForbiddenError("Acesso restrito a administradores")
        g.current_user = payload
        return f(*args, **kwargs)

    return wrapper
