"""Rotas de relatórios/agregação."""
from __future__ import annotations

from flask import Blueprint

from controllers import relatorio_controller
from views import responses

bp = Blueprint("relatorios", __name__)


@bp.get("/relatorios/vendas")
def vendas():
    return responses.ok(relatorio_controller.vendas())
