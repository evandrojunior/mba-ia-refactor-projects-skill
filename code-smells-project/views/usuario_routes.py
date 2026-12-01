"""Rotas de usuários e autenticação.

`/login` retorna o usuário SEM a senha + um token assinado (HMAC).
`/usuarios` e `/usuarios/<id>` nunca expõem a senha.
"""
from __future__ import annotations

from flask import Blueprint, request

from controllers import usuario_controller
from views import responses

bp = Blueprint("usuarios", __name__)


@bp.get("/usuarios")
def listar():
    return responses.ok(usuario_controller.listar())


@bp.get("/usuarios/<int:user_id>")
def detalhe(user_id: int):
    return responses.ok(usuario_controller.detalhe(user_id))


@bp.post("/usuarios")
def criar():
    dados = request.get_json(silent=True)
    return responses.ok(usuario_controller.criar(dados), status=201)


@bp.post("/login")
def login():
    dados = request.get_json(silent=True)
    return responses.ok(usuario_controller.login(dados), message="Login OK")
