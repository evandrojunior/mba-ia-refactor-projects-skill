from flask import jsonify

from constantes import VERSAO
from erros import Removido


class SistemaController:
    def __init__(self, db, admin_service):
        self._db = db
        self._admin_service = admin_service

    def index(self):
        return jsonify({
            "mensagem": "Bem-vindo à API da Loja",
            "versao": VERSAO,
            "endpoints": {
                "produtos": "/produtos",
                "usuarios": "/usuarios",
                "pedidos": "/pedidos",
                "login": "/login",
                "relatorios": "/relatorios/vendas",
                "health": "/health",
            },
        })

    def health(self):
        self._db.ping()
        return jsonify({"status": "ok", "database": "connected", "versao": VERSAO}), 200

    def resetar_banco(self):
        self._admin_service.resetar_banco()
        return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200

    def query_removida(self):
        raise Removido("Execução de SQL arbitrário foi removida")
