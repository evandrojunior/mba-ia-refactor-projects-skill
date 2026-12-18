"""Emissão e verificação do token (HMAC com expiração, via itsdangerous)."""
from itsdangerous import BadData, URLSafeTimedSerializer

from models.user import User
from utils.errors import Forbidden, Unauthorized

TOKEN_SALT = 'auth-token'


def _serializer(secret_key):
    return URLSafeTimedSerializer(secret_key, salt=TOKEN_SALT)


def login(email, password, secret_key):
    user = User.find_by_email(email)
    if not user or not user.check_password(password):
        raise Unauthorized('Credenciais inválidas')
    if not user.active:
        raise Forbidden('Usuário inativo')
    return user, _serializer(secret_key).dumps({'sub': user.id})


def user_from_token(token, secret_key, max_age):
    """Devolve o usuário atual do banco; o papel nunca vem do token."""
    if not token:
        raise Unauthorized('Autenticação necessária')
    try:
        claims = _serializer(secret_key).loads(token, max_age=max_age)
    except BadData:
        raise Unauthorized('Token inválido ou expirado') from None
    user = User.find(claims['sub'])
    if not user or not user.active:
        raise Unauthorized('Token inválido ou expirado')
    return user
