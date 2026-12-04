"""Rotas de usuários e autenticação.

`/login` retorna o usuário SEM a senha + um token assinado (HMAC).
`/usuarios` exige token de administrador (`require_admin`).
`/usuarios/<id>` exige token válido (`require_auth` — próprio usuário ou admin).
`/usuarios` e `/usuarios/<id>` nunca expõem a senha.
"""
from __future__ import annotations

from flask import Blueprint, g, request

from controllers import usuario_controller
from middlewares.auth import current_user, require_admin, require_auth
from views import responses

bp = Blueprint("usuarios", __name__)


@bp.get("/usuarios")
@require_admin
def listar():
    return responses.ok(usuario_controller.listar())


@bp.get("/usuarios/<int:user_id>")
@require_auth
def detalhe(user_id: int):
    return responses.ok(usuario_controller.detalhe(user_id, actor=g.current_user))


@bp.post("/usuarios")
def criar():
    dados = request.get_json(silent=True)
    return responses.ok(
        usuario_controller.criar(dados, actor=current_user()),
        status=201,
    )


@bp.post("/login")
def login():
    dados = request.get_json(silent=True)
    return responses.ok(usuario_controller.login(dados), message="Login OK")
