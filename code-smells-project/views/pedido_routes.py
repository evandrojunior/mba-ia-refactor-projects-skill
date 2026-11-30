from flask import Blueprint, g

from views import validators
from views.responses import success


def create_pedido_blueprint(controller, auth):
    bp = Blueprint("pedidos", __name__)

    @bp.post("/pedidos")
    @auth.require_auth
    def criar_pedido():
        usuario_id, itens = validators.validar_pedido(validators.get_json_body())
        resultado = controller.criar(usuario_id, itens, g.current_user)
        return success(resultado, status=201, mensagem="Pedido criado com sucesso")

    @bp.get("/pedidos")
    @auth.require_admin
    def listar_todos_pedidos():
        return success(controller.listar_todos())

    @bp.get("/pedidos/usuario/<int:usuario_id>")
    @auth.require_auth
    def listar_pedidos_usuario(usuario_id):
        return success(controller.listar_por_usuario(usuario_id, g.current_user))

    @bp.put("/pedidos/<int:pedido_id>/status")
    @auth.require_admin
    def atualizar_status_pedido(pedido_id):
        novo_status = validators.validar_status_pedido(validators.get_json_body())
        controller.atualizar_status(pedido_id, novo_status)
        return success(mensagem="Status atualizado")

    return bp
