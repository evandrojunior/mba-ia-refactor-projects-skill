"""Controller de usuários e autenticação."""
from __future__ import annotations

from models import usuario_model
from services import validation_service


def listar() -> list[dict]:
    return usuario_model.list_all()


def detalhe(user_id: int) -> dict:
    return usuario_model.get_by_id(user_id)


def criar(payload) -> dict:
    data = validation_service.validate_usuario(payload)
    return usuario_model.create(data)


def login(payload) -> dict:
    data = validation_service.validate_login(payload)
    return usuario_model.authenticate(data["email"], data["senha"])
