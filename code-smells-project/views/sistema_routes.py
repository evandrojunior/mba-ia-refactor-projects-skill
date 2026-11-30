import logging

from flask import Blueprint, jsonify

from config.constants import APP_VERSION

logger = logging.getLogger(__name__)


def create_sistema_blueprint(controller, auth):
    bp = Blueprint("sistema", __name__)

    @bp.get("/")
    def index():
        return jsonify({
            "mensagem": "Bem-vindo à API da Loja",
            "versao": APP_VERSION,
            "endpoints": {
                "produtos": "/produtos",
                "usuarios": "/usuarios",
                "pedidos": "/pedidos",
                "login": "/login",
                "relatorios": "/relatorios/vendas",
                "health": "/health",
            },
        })

    @bp.get("/health")
    def health_check():
        try:
            return jsonify(controller.health()), 200
        except Exception:
            logger.exception("Falha no health check")
            return jsonify({"status": "erro"}), 500

    @bp.post("/admin/reset-db")
    @auth.require_admin
    def reset_database():
        controller.resetar_banco()
        return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200

    return bp
