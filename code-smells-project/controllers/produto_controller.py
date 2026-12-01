"""Controller de produtos: orquestra validação + repositório."""
from __future__ import annotations

from models import produto_model
from services import validation_service


def listar() -> list[dict]:
    return produto_model.list_all()


def buscar(filtros: dict) -> list[dict]:
    return produto_model.search(filtros)


def detalhe(product_id: int) -> dict:
    return produto_model.get_by_id(product_id)


def criar(payload) -> dict:
    data = validation_service.validate_produto(payload)
    return {"id": produto_model.create(data)}


def atualizar(product_id: int, payload) -> dict:
    data = validation_service.validate_produto(payload)
    return produto_model.update(product_id, data)


def remover(product_id: int) -> None:
    produto_model.delete(product_id)
