"""Rotas de produtos.

Observação sobre a ordem: a rota estática `/produtos/busca` é declarada antes de
`/produtos/<int:id>` (com conversor `int`, "busca" nunca casaria, mas manter a
ordem deixa a intenção explícita).
"""
from __future__ import annotations

from flask import Blueprint, request

from controllers import produto_controller
from services import validation_service
from views import responses

bp = Blueprint("produtos", __name__)


@bp.get("/produtos/busca")
def buscar():
    filtros = validation_service.validate_busca(request.args)
    resultados = produto_controller.buscar(filtros)
    return responses.ok(resultados, total=len(resultados))


@bp.get("/produtos")
def listar():
    return responses.ok(produto_controller.listar())


@bp.get("/produtos/<int:product_id>")
def detalhe(product_id: int):
    return responses.ok(produto_controller.detalhe(product_id))


@bp.post("/produtos")
def criar():
    dados = request.get_json(silent=True)
    return responses.ok(produto_controller.criar(dados), status=201, message="Produto criado")


@bp.put("/produtos/<int:product_id>")
def atualizar(product_id: int):
    dados = request.get_json(silent=True)
    produto_controller.atualizar(product_id, dados)
    return responses.ok(message="Produto atualizado")


@bp.delete("/produtos/<int:product_id>")
def remover(product_id: int):
    produto_controller.remover(product_id)
    return responses.ok(message="Produto deletado")
