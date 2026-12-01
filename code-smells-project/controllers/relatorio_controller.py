"""Controller de relatórios (agregação)."""
from __future__ import annotations

from models import relatorio_model


def vendas() -> dict:
    return relatorio_model.build()
