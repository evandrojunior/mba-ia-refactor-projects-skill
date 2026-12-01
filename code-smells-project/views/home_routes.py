"""Rotas raiz e saúde (`GET /`, `GET /health`).

`/health` NUNCA expõe segredos (`secret_key`, `db_path`, `debug`) — corrigido.
"""
from __future__ import annotations

from flask import Blueprint, jsonify

from config.settings import settings
from database import get_db
from views import responses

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
    db = get_db()
    produtos = db.execute("SELECT COUNT(*) AS c FROM produtos").fetchone()["c"]
    usuarios = db.execute("SELECT COUNT(*) AS c FROM usuarios").fetchone()["c"]
    pedidos = db.execute("SELECT COUNT(*) AS c FROM pedidos").fetchone()["c"]
    return jsonify(
        {
            "status": "ok",
            "database": "connected",
            "counts": {
                "produtos": produtos,
                "usuarios": usuarios,
                "pedidos": pedidos,
            },
            "versao": settings.APP_VERSION,
            "ambiente": settings.ENVIRONMENT,
        }
    ), 200
