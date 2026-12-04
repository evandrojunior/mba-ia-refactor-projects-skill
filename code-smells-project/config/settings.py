"""Camada de configuração (Config Layer).

Única fonte de verdade para segredos, parâmetros de runtime e constantes de
negócio. Nada de segredo é hardcoded no restante do projeto: tudo vem de
variáveis de ambiente (com defaults seguros para desenvolvimento).
"""
from __future__ import annotations

import os
import secrets


def _load_cors_origins(raw: str) -> list:
    """Converte a variável CORS_ORIGINS (vírgula-separada) em lista.

    Padrão restrito a origens locais de desenvolvimento (sem wildcard `*`).
    """
    origins = [item.strip() for item in raw.split(",") if item.strip()]
    return origins or ["http://localhost:3000", "http://127.0.0.1:5000"]


class Settings:
    # --- Segredos / runtime (nunca hardcoded fora daqui) ---
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    DEBUG = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    HOST = os.environ.get("HOST", "127.0.0.1")
    PORT = int(os.environ.get("PORT", "5000"))
    DB_PATH = os.environ.get("DB_PATH", "loja.db")
    ENVIRONMENT = os.environ.get(
        "APP_ENVIRONMENT",
        "desenvolvimento" if DEBUG else "producao",
    )
    CORS_ORIGINS = _load_cors_origins(
        os.environ.get("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:5000")
    )
    APP_VERSION = os.environ.get("APP_VERSION", "1.0.0")
    TOKEN_TTL_SECONDS = int(os.environ.get("TOKEN_TTL_SECONDS", "3600"))

    # --- Constantes de negócio (substituem "números mágicos") ---
    NOME_MIN_LEN = 2
    NOME_MAX_LEN = 200
    VALID_CATEGORIES = [
        "informatica",
        "moveis",
        "vestuario",
        "geral",
        "eletronicos",
        "livros",
    ]
    VALID_ORDER_STATUSES = [
        "pendente",
        "aprovado",
        "enviado",
        "entregue",
        "cancelado",
    ]
    # Cada item é (faturamento_minimo, fracao_de_desconto). Avaliado do maior
    # para o menor; o primeiro que "cabe" define o desconto aplicável.
    DISCOUNT_TIERS = [
        (10000, 0.10),
        (5000, 0.05),
        (1000, 0.02),
    ]
    USUARIO_TIPOS = ["cliente", "admin"]


settings = Settings()
