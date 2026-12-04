"""Repositório de operações de sistema (health counts e reset)."""
from __future__ import annotations

from database import get_db


def get_counts() -> dict[str, int]:
    db = get_db()
    produtos = db.execute("SELECT COUNT(*) AS c FROM produtos").fetchone()["c"]
    usuarios = db.execute("SELECT COUNT(*) AS c FROM usuarios").fetchone()["c"]
    pedidos = db.execute("SELECT COUNT(*) AS c FROM pedidos").fetchone()["c"]
    return {
        "produtos": produtos,
        "usuarios": usuarios,
        "pedidos": pedidos,
    }


def reset_all() -> None:
    db = get_db()
    with db:  # exclusão atômica (FK + cascade no schema cuidam dos órfãos)
        db.execute("DELETE FROM itens_pedido")
        db.execute("DELETE FROM pedidos")
        db.execute("DELETE FROM produtos")
        db.execute("DELETE FROM usuarios")
