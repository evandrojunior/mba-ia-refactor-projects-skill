"""Tratamento central: toda falha sai como {"error": ...}."""
from flask import jsonify
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm.exc import StaleDataError
from werkzeug.exceptions import HTTPException

from database import db
from utils.errors import AppError


def register_error_handlers(app):
    def respond(message, status):
        return jsonify({'error': message}), status

    @app.errorhandler(AppError)
    def handle_app_error(error):
        db.session.rollback()
        return respond(error.message, error.status_code)

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        return respond(error.description, error.code)

    @app.errorhandler(IntegrityError)
    def handle_integrity_error(error):
        db.session.rollback()
        app.logger.warning('Conflito de integridade: %s', error.orig)
        return respond('Conflito com o estado atual dos dados', 409)

    @app.errorhandler(StaleDataError)
    def handle_stale_data(error):
        db.session.rollback()
        return respond('Registro não encontrado', 404)

    @app.errorhandler(OverflowError)
    def handle_overflow(error):
        db.session.rollback()
        return respond('Número fora do intervalo permitido', 400)

    @app.errorhandler(Exception)
    def handle_unexpected(error):
        db.session.rollback()
        app.logger.exception('Erro não tratado')
        return respond('Erro interno', 500)
