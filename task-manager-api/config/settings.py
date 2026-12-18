"""Único ponto de leitura do ambiente."""
import logging
import os
import secrets

logger = logging.getLogger(__name__)

DEFAULT_HOST = '127.0.0.1'
DEFAULT_PORT = 5000
DEFAULT_TOKEN_TTL_SECONDS = 3600


def load_settings():
    secret_key = os.getenv('SECRET_KEY')
    if not secret_key:
        secret_key = secrets.token_urlsafe(32)
        logger.warning('SECRET_KEY não definida: usando chave aleatória; '
                       'os tokens deixam de valer quando a aplicação reinicia')

    return {
        'SECRET_KEY': secret_key,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///tasks.db',
        'SQLALCHEMY_TRACK_MODIFICATIONS': False,
        'TOKEN_TTL_SECONDS': int(os.getenv('TOKEN_TTL_SECONDS') or DEFAULT_TOKEN_TTL_SECONDS),
        'HOST': os.getenv('HOST') or DEFAULT_HOST,
        'PORT': int(os.getenv('PORT') or DEFAULT_PORT),
        'DEBUG': os.getenv('FLASK_DEBUG') == '1',
    }


def load_seed_passwords():
    return {
        'admin': os.getenv('SEED_ADMIN_PASSWORD') or None,
        'user': os.getenv('SEED_USER_PASSWORD') or None,
        'manager': os.getenv('SEED_MANAGER_PASSWORD') or None,
    }
