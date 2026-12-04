"""Controller de sistema (health e administração)."""
from __future__ import annotations

import logging

from config.settings import settings
from models import sistema_model

logger = logging.getLogger("loja.sistema")


def health_status() -> dict:
    counts = sistema_model.get_counts()
    return {
        "status": "ok",
        "database": "connected",
        "counts": counts,
        "versao": settings.APP_VERSION,
        "ambiente": settings.ENVIRONMENT,
    }


def reset_database() -> None:
    sistema_model.reset_all()
    logger.warning("Banco de dados resetado via /admin/reset-db")
