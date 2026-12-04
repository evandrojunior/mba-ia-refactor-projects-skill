"""Rotas raiz e saúde (`GET /`, `GET /health`).

`/health` NUNCA expõe segredos (`secret_key`, `db_path`, `debug`) — corrigido.
"""
from __future__ import annotations

from flask import Blueprint, jsonify

from config.settings import settings
from controllers import sistema_controller

bp = Blueprint("home", __name__)


@bp.get("/")
def index():
    return jsonify(
        {
            "mensagem": "Bem-vindo à API da Loja",
            "versao": settings.APP_VERSION,
            "endpoints": {
                "produtos": "/produtos",
                "usuarios": "/usuarios",
                "pedidos": "/pedidos",
                "login": "/login",
                "relatorios": "/relatorios/vendas",
                "health": "/health",
            },
        }
    ), 200


@bp.get("/health")
def health_check():
    return jsonify(sistema_controller.health_status()), 200
