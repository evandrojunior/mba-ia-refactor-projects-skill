"""Guardas de autenticação/autorização baseadas em token Bearer assinado."""
from functools import wraps

from flask import g, request

from config.constants import TIPO_USUARIO_ADMIN
from errors import ForbiddenError, UnauthorizedError


class AuthMiddleware:
    def __init__(self, security_service, load_usuario):
        """`load_usuario(usuario_id)` devolve o usuário atual do banco (ou None)."""
        self._security = security_service
        self._load_usuario = load_usuario

    def _authenticate(self):
        header = request.headers.get("Authorization", "")
        scheme, _, token = header.partition(" ")
        if scheme.lower() != "bearer" or not token:
            raise UnauthorizedError("Autenticação necessária")
        usuario = self._load_usuario(self._security.verify_token(token))
        if usuario is None:
            raise UnauthorizedError("Usuário do token não existe mais")
        g.current_user = usuario
        return usuario

    def require_auth(self, view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            self._authenticate()
            return view(*args, **kwargs)

        return wrapper

    def require_admin(self, view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            usuario = self._authenticate()
            if usuario["tipo"] != TIPO_USUARIO_ADMIN:
                raise ForbiddenError("Acesso restrito a administradores")
            return view(*args, **kwargs)

        return wrapper
