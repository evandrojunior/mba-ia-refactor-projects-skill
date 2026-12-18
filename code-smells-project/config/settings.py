"""Único ponto de leitura do ambiente."""
import logging
import os
import secrets
from dataclasses import dataclass
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Settings:
    secret_key: str
    admin_password: Optional[str]
    seed_user_password: Optional[str]
    debug: bool
    host: str
    port: int
    token_ttl: int
    db_path: str = "loja.db"


def carregar_settings():
    secret_key = os.getenv("SECRET_KEY")
    if not secret_key:
        secret_key = secrets.token_urlsafe(32)
        logger.warning("SECRET_KEY não definida: chave aleatória gerada; tokens expiram ao reiniciar")

    return Settings(
        secret_key=secret_key,
        admin_password=os.getenv("ADMIN_PASSWORD") or None,
        seed_user_password=os.getenv("SEED_USER_PASSWORD") or None,
        debug=(os.getenv("DEBUG") or "").lower() in ("1", "true"),
        host=os.getenv("HOST") or "0.0.0.0",
        port=int(os.getenv("PORT") or 5000),
        token_ttl=int(os.getenv("TOKEN_TTL") or 3600),
    )
