"""Handler de erro centralizado (substitui os `except` + `str(e)` dos handlers).

Mapeia `AppError` e exceções inesperadas para respostas JSON consistentes,
SEM vazar stack traces ou detalhes de banco ao cliente (só no log).
"""
from __future__ import annotations

import logging

from flask import Flask, jsonify

from middlewares.errors import AppError

logger = logging.getLogger("loja")


def register(app: Flask) -> None:
    @app.errorhandler(AppError)
    def _handle_app_error(error: AppError):
        payload = {"sucesso": False, "erro": error.message}
        if getattr(error, "detail", None):
            payload["detalhe"] = error.detail
        logger.warning("AppError %s: %s", error.status_code, error.message)
        return jsonify(payload), error.status_code

    @app.errorhandler(Exception)
    def _handle_unexpected(error: Exception):
        # Nunca expõe o detalhe interno/SQL ao cliente.
        logger.exception("Erro não tratado: %s", error)
        return jsonify({"sucesso": False, "erro": "Erro interno do servidor"}), 500

    @app.errorhandler(404)
    def _handle_404(_error):
        return jsonify({"sucesso": False, "erro": "Recurso não encontrado"}), 404

    @app.errorhandler(405)
    def _handle_405(_error):
        return jsonify({"sucesso": False, "erro": "Método não permitido"}), 405
