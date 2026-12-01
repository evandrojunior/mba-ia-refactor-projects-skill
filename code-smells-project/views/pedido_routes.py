"""Rotas de pedidos.

Notificações são delegadas a `services.notification_service` (logging estruturado),
substituindo os `print("ENVIANDO EMAIL/SMS/PUSH ...")` do legado.
"""
from __future__ import annotations

from flask import Blueprint, request

from controllers import pedido_controller
from services import notification_service, validation_service
from views import responses

bp = Blueprint("pedidos", __name__)


@bp.post("/pedidos")
def criar():
    dados = request.get_json(silent=True)
    usuario_id, itens = validation_service.validate_pedido(dados)
    resultado = pedido_controller.criar(usuario_id, itens)
    notification_service.notify_new_order(resultado["pedido_id"], usuario_id)
    return responses.ok(resultado, status=201, message="Pedido criado com sucesso")


@bp.get("/pedidos")
def listar_todos():
    return responses.ok(pedido_controller.listar_todos())


@bp.get("/pedidos/usuario/<int:usuario_id>")
def listar_usuario(usuario_id: int):
    return responses.ok(pedido_controller.listar_usuario(usuario_id))


@bp.put("/pedidos/<int:pedido_id>/status")
def atualizar_status(pedido_id: int):
    dados = request.get_json(silent=True)
    status = validation_service.validate_status(dados)
    pedido_controller.atualizar_status(pedido_id, status)
    notification_service.notify_status_change(pedido_id, status)
    return responses.ok(message="Status atualizado")
