"""Centralized error handler: maps typed application errors to HTTP responses.

Replaces scattered `except: return jsonify({'error': ...}), 500` blocks.
Never leaks internal details (stack traces, DB errors) to the client.
"""
import logging
from flask import jsonify
from utils.exceptions import AppError

logger = logging.getLogger(__name__)


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def handle_app_error(error: AppError):
        logger.info("AppError [%d]: %s", error.status_code, error.message)
        return jsonify({"error": error.message}), error.status_code

    @app.errorhandler(500)
    def handle_server_error(error):
        logger.exception("Unhandled 500 error")
        return jsonify({"error": "Erro interno do servidor"}), 500

    @app.errorhandler(404)
    def handle_not_found(error):
        return jsonify({"error": "Recurso não encontrado"}), 404
