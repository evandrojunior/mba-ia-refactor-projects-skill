"""Rotas administrativas (protegidas por `require_admin`).

`/admin/reset-db` agora exige token de administrador.
O antigo `POST /admin/query` (execução de SQL arbitrário do cliente) foi
REMOVIDO — era uma backdoor crítica. Ações sensíveis devem ser expressas como
endpoints específicos e paramétricos, nunca como SQL livre.
"""
from __future__ import annotations

from flask import Blueprint

from database import get_db
from middlewares.auth import require_admin
from views import responses

bp = Blueprint("admin", __name__)


@bp.post("/admin/reset-db")
@require_admin
def reset_database():
    db = get_db()
    with db:  # exclusão atômica (FK + cascade no schema cuidam dos órfãos)
        db.execute("DELETE FROM itens_pedido")
        db.execute("DELETE FROM pedidos")
        db.execute("DELETE FROM produtos")
        db.execute("DELETE FROM usuarios")
    return responses.ok(message="Banco de dados resetado")
