"""Configuração via variáveis de ambiente (ver .env.example)."""
import logging
import os
import secrets

logger = logging.getLogger(__name__)


class Settings:
    def __init__(self):
        secret = os.environ.get("SECRET_KEY")
        if not secret:
            # Chave efêmera: tokens emitidos deixam de valer ao reiniciar. Defina SECRET_KEY em produção.
            secret = secrets.token_hex(32)
            logger.warning("SECRET_KEY não definida; usando chave aleatória efêmera.")
        self.SECRET_KEY = secret
        self.DEBUG = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
        self.DB_PATH = os.environ.get("DB_PATH", "loja.db")
        self.HOST = os.environ.get("HOST", "127.0.0.1")
        self.PORT = int(os.environ.get("PORT", "5000"))
