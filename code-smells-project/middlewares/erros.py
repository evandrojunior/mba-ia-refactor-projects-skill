"""Tratamento central: todo erro sai como {"erro": ..., "sucesso": false}."""
import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

from erros import ErroAplicacao

logger = logging.getLogger(__name__)


def _resposta(mensagem, status):
    return jsonify({"erro": mensagem, "sucesso": False}), status


def registrar_erros(app):
    @app.errorhandler(ErroAplicacao)
    def erro_de_dominio(erro):
        return _resposta(str(erro), erro.status)

    @app.errorhandler(OverflowError)
    def numero_grande_demais(_erro):
        return _resposta("Número fora do intervalo permitido", 400)

    @app.errorhandler(HTTPException)
    def erro_http(erro):
        if erro.code < 400:  # redirecionamentos do roteador
            return erro
        resposta, status = _resposta(erro.description, erro.code)
        for nome, valor in erro.get_headers():
            if nome.lower() != "content-type":
                resposta.headers[nome] = valor
        return resposta, status

    @app.errorhandler(Exception)
    def erro_inesperado(erro):
        logger.exception("Erro não tratado", exc_info=erro)
        return _resposta("Erro interno", 500)
