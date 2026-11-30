"""Formatação consistente das respostas JSON."""
from flask import jsonify


def success(dados=None, status=200, **extra):
    body = {}
    if dados is not None:
        body["dados"] = dados
    body.update(extra)
    body["sucesso"] = True
    return jsonify(body), status
