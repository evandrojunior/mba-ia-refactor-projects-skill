"""Rotas administrativas (protegidas por `require_admin`).

`/admin/reset-db` exige token de administrador e delega para `sistema_controller`.
O antigo `POST /admin/query` (execução de SQL arbitrário do cliente) foi
REMOVIDO — era uma backdoor crítica. Ações sensíveis devem ser expressas como
endpoints específicos e paramétricos, nunca como SQL livre.
"""
from __future__ import annotations

from flask import Blueprint

from controllers import sistema_controller
from middlewares.auth import require_admin
from views import responses

bp = Blueprint("admin", __name__)


@bp.post("/admin/reset-db")
@require_admin
def reset_database():
    sistema_controller.reset_database()
    return responses.ok(message="Banco de dados resetado")
