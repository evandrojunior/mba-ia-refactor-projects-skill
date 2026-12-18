"""Guards declarados nas rotas. O usuário autenticado fica em g.current_user."""
from functools import wraps

from flask import current_app, g, request

from services import auth_service
from utils.errors import Forbidden, Unauthorized


def _authenticate():
    scheme, _, token = request.headers.get('Authorization', '').partition(' ')
    return auth_service.user_from_token(
        token.strip() if scheme.lower() == 'bearer' else None,
        current_app.config['SECRET_KEY'],
        current_app.config['TOKEN_TTL_SECONDS'],
    )


def public(view):
    return view


def optional_auth(view):
    """Rota pública que reconhece um admin; token ausente ou inválido vale como anônimo."""
    @wraps(view)
    def guarded(*args, **kwargs):
        try:
            g.current_user = _authenticate()
        except Unauthorized:
            g.current_user = None
        return view(*args, **kwargs)
    return guarded


def login_required(view):
    @wraps(view)
    def guarded(*args, **kwargs):
        g.current_user = _authenticate()
        return view(*args, **kwargs)
    return guarded


def admin_required(view):
    @wraps(view)
    @login_required
    def guarded(*args, **kwargs):
        if not g.current_user.is_admin():
            raise Forbidden('Acesso restrito a administradores')
        return view(*args, **kwargs)
    return guarded


def self_or_admin(view):
    """Para rotas com <int:user_id>."""
    @wraps(view)
    @login_required
    def guarded(*args, **kwargs):
        if not g.current_user.is_admin() and g.current_user.id != kwargs['user_id']:
            raise Forbidden('Acesso negado')
        return view(*args, **kwargs)
    return guarded
