"""Token assinado com expiração e guards de acesso."""
from functools import wraps

from flask import g, request
from itsdangerous import BadData, URLSafeTimedSerializer

from constantes import PAPEL_ADMIN
from erros import AcessoNegado, NaoAutenticado


class Tokens:
    def __init__(self, secret_key, ttl):
        self._serializer = URLSafeTimedSerializer(secret_key, salt="auth")
        self._ttl = ttl

    def emitir(self, usuario_id):
        return self._serializer.dumps({"sub": usuario_id})

    def ler(self, token):
        """Id do usuário, ou None se a assinatura for inválida ou o token tiver expirado."""
        try:
            return self._serializer.loads(token, max_age=self._ttl)["sub"]
        except BadData:
            return None


class Auth:
    def __init__(self, tokens, usuarios):
        self._tokens = tokens
        self._usuarios = usuarios

    def _usuario_atual(self):
        esquema, _, token = request.headers.get("Authorization", "").partition(" ")
        usuario_id = self._tokens.ler(token) if esquema.lower() == "bearer" else None
        # existência e papel vêm do banco, nunca do token
        usuario = self._usuarios.buscar_por_id(usuario_id) if usuario_id is not None else None
        if not usuario:
            raise NaoAutenticado("Autenticação necessária")
        return usuario

    def _guard(self, view, permitido):
        @wraps(view)
        def protegida(*args, **kwargs):
            g.usuario = self._usuario_atual()
            if not permitido(g.usuario, kwargs):
                raise AcessoNegado("Acesso negado")
            return view(*args, **kwargs)
        return protegida

    def autenticado(self, view):
        return self._guard(view, lambda usuario, _: True)

    def admin(self, view):
        return self._guard(view, lambda usuario, _: usuario["tipo"] == PAPEL_ADMIN)

    def dono_ou_admin(self, view):
        """Para rotas com <usuario_id> no caminho."""
        return self._guard(
            view,
            lambda usuario, params: usuario["tipo"] == PAPEL_ADMIN or usuario["id"] == params["usuario_id"],
        )
