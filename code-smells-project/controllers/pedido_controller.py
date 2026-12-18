from flask import g, jsonify

from constantes import PAPEL_ADMIN, STATUS_PEDIDO
from controllers import validadores
from erros import AcessoNegado, DadosInvalidos


class PedidoController:
    def __init__(self, service, pedidos):
        self._service = service
        self._pedidos = pedidos

    def criar(self):
        dados = validadores.corpo_objeto()
        usuario_id = validadores.usuario_do_pedido(dados)
        if usuario_id != g.usuario["id"] and g.usuario["tipo"] != PAPEL_ADMIN:
            raise AcessoNegado("Acesso negado")
        resultado = self._service.criar(usuario_id, validadores.itens_do_pedido(dados))
        return jsonify({"dados": resultado, "sucesso": True, "mensagem": "Pedido criado com sucesso"}), 201

    def listar_todos(self):
        return jsonify({"dados": self._pedidos.listar(), "sucesso": True}), 200

    def listar_do_usuario(self, usuario_id):
        return jsonify({"dados": self._pedidos.listar(usuario_id), "sucesso": True}), 200

    def atualizar_status(self, pedido_id):
        status = validadores.corpo_objeto(aceitar_vazio=True).get("status")
        if status not in STATUS_PEDIDO:
            raise DadosInvalidos("Status inválido")
        self._service.atualizar_status(pedido_id, status)
        return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200
