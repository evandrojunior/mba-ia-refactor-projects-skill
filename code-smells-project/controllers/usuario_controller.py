"""Controller de usuários e autenticação."""
from __future__ import annotations

from middlewares.errors import ForbiddenError, UnauthorizedError
from models import usuario_model
from services import validation_service


def listar() -> list[dict]:
    return usuario_model.list_all()


def detalhe(user_id: int, actor: dict | None = None) -> dict:
    if actor is None:
        raise UnauthorizedError("Autenticação necessária")
    if actor.get("tipo") != "admin" and actor.get("sub") != user_id:
        raise ForbiddenError("Acesso restrito ao próprio usuário ou a administradores")
    return usuario_model.get_by_id(user_id)


def criar(payload, actor: dict | None = None) -> dict:
    data = validation_service.validate_usuario(payload)
    if data["tipo"] == "admin" and (actor is None or actor.get("tipo") != "admin"):
        raise ForbiddenError("Apenas administradores podem criar usuários administradores")
    return usuario_model.create(data)


def login(payload) -> dict:
    data = validation_service.validate_login(payload)
    return usuario_model.authenticate(data["email"], data["senha"])
