"""Validadores de entrada reutilizáveis (camada View/Schema).

Centraliza as regras de validação que estavam duplicadas entre
`criar_produto`/`atualizar_produto` e espalhadas pelos handlers, eliminando o
DRY e garantindo que payloads malformados retornem 400 (e não 500).
"""
from __future__ import annotations

import re

from middlewares.errors import ValidationError
from config.settings import settings

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _as_number(value, label: str):
    try:
        return float(value)
    except (TypeError, ValueError):
        raise ValidationError(
            f"{label} deve ser numérico",
            detail={"campo": label},
        )


def validate_produto(payload, *, allow_partial: bool = False) -> dict:
    """Valida e normaliza um payload de produto (criação/edição).

    Aplicamos a MESMA validação em create e update, corrigindo a inconsistência
    original (update não validava categoria nem tamanho do nome).
    """
    if not isinstance(payload, dict):
        raise ValidationError("Dados inválidos")

    nome = payload.get("nome")
    descricao = payload.get("descricao", "")
    categoria = payload.get("categoria", "geral")
    preco = payload.get("preco")
    estoque = payload.get("estoque")

    if nome is None or nome == "":
        raise ValidationError("Nome é obrigatório")
    nome = str(nome)
    if len(nome) < settings.NOME_MIN_LEN:
        raise ValidationError("Nome muito curto", detail={"minimo": settings.NOME_MIN_LEN})
    if len(nome) > settings.NOME_MAX_LEN:
        raise ValidationError("Nome muito longo", detail={"maximo": settings.NOME_MAX_LEN})

    if categoria not in settings.VALID_CATEGORIES:
        raise ValidationError(
            "Categoria inválida",
            detail={"validas": settings.VALID_CATEGORIES},
        )

    if preco is None:
        raise ValidationError("Preço é obrigatório")
    preco = _as_number(preco, "Preço")
    if preco < 0:
        raise ValidationError("Preço não pode ser negativo")

    if estoque is None:
        raise ValidationError("Estoque é obrigatório")
    estoque = int(_as_number(estoque, "Estoque"))
    if estoque < 0:
        raise ValidationError("Estoque não pode ser negativo")

    return {
        "nome": nome,
        "descricao": str(descricao),
        "preco": preco,
        "estoque": estoque,
        "categoria": categoria,
    }


def validate_usuario(payload) -> dict:
    if not isinstance(payload, dict):
        raise ValidationError("Dados inválidos")

    nome = payload.get("nome")
    email = payload.get("email")
    senha = payload.get("senha")

    if not nome or not email or not senha:
        raise ValidationError("Nome, email e senha são obrigatórios")

    nome = str(nome).strip()
    email = str(email).strip()
    senha = str(senha)
    if not nome or not email or not senha:
        raise ValidationError("Nome, email e senha são obrigatórios")
    if not _EMAIL_RE.match(email):
        raise ValidationError("Email inválido")

    tipo = payload.get("tipo", "cliente")
    if tipo not in settings.USUARIO_TIPOS:
        raise ValidationError("Tipo inválido", detail={"validos": settings.USUARIO_TIPOS})

    return {
        "nome": nome,
        "email": email,
        "senha": senha,
        "tipo": tipo,
    }


def validate_login(payload) -> dict:
    if not isinstance(payload, dict):
        raise ValidationError("Dados inválidos")

    email = payload.get("email")
    senha = payload.get("senha")

    if not email or not senha:
        raise ValidationError("Email e senha são obrigatórios")

    return {"email": str(email), "senha": str(senha)}


def validate_pedido(payload) -> tuple:
    if not isinstance(payload, dict):
        raise ValidationError("Dados inválidos")

    usuario_id = payload.get("usuario_id")
    if not usuario_id:
        raise ValidationError("Usuario ID é obrigatório")
    try:
        usuario_id = int(usuario_id)
    except (TypeError, ValueError):
        raise ValidationError("Usuario ID inválido")

    itens = payload.get("itens")
    if not itens or not isinstance(itens, list):
        raise ValidationError("Pedido deve ter pelo menos 1 item")

    itens_normalizados = []
    for item in itens:
        if not isinstance(item, dict) or "produto_id" not in item or "quantidade" not in item:
            raise ValidationError(
                "Item inválido: 'produto_id' e 'quantidade' são obrigatórios"
            )
        try:
            produto_id = int(item["produto_id"])
            quantidade = int(item["quantidade"])
        except (TypeError, ValueError):
            raise ValidationError("produto_id e quantidade devem ser numéricos")
        itens_normalizados.append({"produto_id": produto_id, "quantidade": quantidade})

    return usuario_id, itens_normalizados


def validate_status(payload) -> str:
    if not isinstance(payload, dict):
        raise ValidationError("Dados inválidos")

    status = payload.get("status")
    if status not in settings.VALID_ORDER_STATUSES:
        raise ValidationError(
            "Status inválido", detail={"validos": settings.VALID_ORDER_STATUSES}
        )
    return status


def validate_busca(args) -> dict:
    """Normaliza os filtros de `GET /produtos/busca`, convertendo para 400
    em vez de 500 quando os valores de preço não são numéricos."""
    filtros = {}
    termo = args.get("q")
    categoria = args.get("categoria")

    if termo:
        filtros["termo"] = termo
    if categoria:
        filtros["categoria"] = categoria

    for key in ("preco_min", "preco_max"):
        valor = args.get(key)
        if valor:
            try:
                filtros[key] = float(valor)
            except (TypeError, ValueError):
                raise ValidationError(f"{key} inválido", detail={"campo": key})

    return filtros
