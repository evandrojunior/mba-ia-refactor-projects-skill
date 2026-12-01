"""Controller de pedidos."""
from __future__ import annotations

from models import pedido_model


def criar(usuario_id: int, itens: list[dict]) -> dict:
    return pedido_model.create(usuario_id, itens)


def listar_todos() -> list[dict]:
    return pedido_model.list_all()


def listar_usuario(usuario_id: int) -> list[dict]:
    return pedido_model.list_by_user(usuario_id)


def atualizar_status(pedido_id: int, status: str) -> dict:
    return pedido_model.update_status(pedido_id, status)
