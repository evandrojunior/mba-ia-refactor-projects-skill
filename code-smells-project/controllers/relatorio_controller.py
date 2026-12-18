from flask import jsonify


class RelatorioController:
    def __init__(self, service):
        self._service = service

    def vendas(self):
        return jsonify({"dados": self._service.vendas(), "sucesso": True}), 200
