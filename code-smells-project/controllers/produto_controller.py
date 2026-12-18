import logging

from flask import jsonify, request

from controllers import validadores

logger = logging.getLogger(__name__)


class ProdutoController:
    def __init__(self, service, produtos):
        self._service = service
        self._produtos = produtos

    def listar(self):
        return jsonify({"dados": self._produtos.listar(), "sucesso": True}), 200

    def buscar_por_termo(self):
        resultados = self._produtos.buscar(
            request.args.get("q", ""),
            request.args.get("categoria"),
            validadores.preco_de_filtro(request.args.get("preco_min"), "preco_min"),
            validadores.preco_de_filtro(request.args.get("preco_max"), "preco_max"),
        )
        return jsonify({"dados": resultados, "total": len(resultados), "sucesso": True}), 200

    def obter(self, produto_id):
        return jsonify({"dados": self._service.obter(produto_id), "sucesso": True}), 200

    def criar(self):
        campos = validadores.produto(validadores.corpo_objeto())
        produto_id = self._produtos.criar(**campos)
        logger.info("Produto criado com ID %s", produto_id)
        return jsonify({"dados": {"id": produto_id}, "sucesso": True, "mensagem": "Produto criado"}), 201

    def atualizar(self, produto_id):
        self._service.obter(produto_id)
        campos = validadores.produto(validadores.corpo_objeto())
        self._service.atualizar(produto_id, campos)
        return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200

    def excluir(self, produto_id):
        self._service.excluir(produto_id)
        logger.info("Produto %s deletado", produto_id)
        return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200
