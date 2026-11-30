"""Validação de entrada HTTP (reutilizável entre rotas)."""
from flask import request

from config.constants import (
    CATEGORIA_PADRAO,
    CATEGORIAS_VALIDAS,
    NOME_PRODUTO_MAX,
    NOME_PRODUTO_MIN,
    STATUS_PEDIDO_VALIDOS,
)
from errors import ValidationError


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def get_json_body():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict) or not dados:
        raise ValidationError("Dados inválidos")
    return dados


def validar_produto(dados):
    for campo, rotulo in (("nome", "Nome"), ("preco", "Preço"), ("estoque", "Estoque")):
        if campo not in dados:
            raise ValidationError(f"{rotulo} é obrigatório")

    nome = dados["nome"]
    descricao = dados.get("descricao", "")
    preco = dados["preco"]
    estoque = dados["estoque"]
    categoria = dados.get("categoria", CATEGORIA_PADRAO)

    if not isinstance(nome, str):
        raise ValidationError("Nome inválido")
    if not isinstance(descricao, str):
        raise ValidationError("Descrição inválida")
    if not _is_number(preco):
        raise ValidationError("Preço inválido")
    if not _is_int(estoque):
        raise ValidationError("Estoque inválido")
    if preco < 0:
        raise ValidationError("Preço não pode ser negativo")
    if estoque < 0:
        raise ValidationError("Estoque não pode ser negativo")
    if len(nome) < NOME_PRODUTO_MIN:
        raise ValidationError("Nome muito curto")
    if len(nome) > NOME_PRODUTO_MAX:
        raise ValidationError("Nome muito longo")
    if categoria not in CATEGORIAS_VALIDAS:
        raise ValidationError("Categoria inválida. Válidas: " + str(CATEGORIAS_VALIDAS))

    return {"nome": nome, "descricao": descricao, "preco": preco, "estoque": estoque, "categoria": categoria}


def validar_filtros_busca(args):
    def _to_float(nome):
        valor = args.get(nome)
        if valor in (None, ""):
            return None
        try:
            return float(valor)
        except ValueError:
            raise ValidationError(f"{nome} inválido")

    return {
        "termo": args.get("q", ""),
        "categoria": args.get("categoria") or None,
        "preco_min": _to_float("preco_min"),
        "preco_max": _to_float("preco_max"),
    }


def _texto_obrigatorio(dados, campo):
    valor = dados.get(campo, "")
    return valor if isinstance(valor, str) and valor else None


def validar_usuario(dados):
    nome, email, senha = (_texto_obrigatorio(dados, c) for c in ("nome", "email", "senha"))
    if not nome or not email or not senha:
        raise ValidationError("Nome, email e senha são obrigatórios")
    return nome, email, senha


def validar_login(dados):
    email, senha = (_texto_obrigatorio(dados, c) for c in ("email", "senha"))
    if not email or not senha:
        raise ValidationError("Email e senha são obrigatórios")
    return email, senha


def validar_pedido(dados):
    usuario_id = dados.get("usuario_id")
    itens = dados.get("itens", [])

    if not usuario_id:
        raise ValidationError("Usuario ID é obrigatório")
    if not _is_int(usuario_id):
        raise ValidationError("Usuario ID inválido")
    if not isinstance(itens, list) or len(itens) == 0:
        raise ValidationError("Pedido deve ter pelo menos 1 item")

    itens_validos = []
    for item in itens:
        if (
            not isinstance(item, dict)
            or not _is_int(item.get("produto_id"))
            or not _is_int(item.get("quantidade"))
            or item["quantidade"] <= 0
        ):
            raise ValidationError("Item inválido: informe produto_id e quantidade (inteiro positivo)")
        itens_validos.append({"produto_id": item["produto_id"], "quantidade": item["quantidade"]})

    return usuario_id, itens_validos


def validar_status_pedido(dados):
    status = dados.get("status", "")
    if status not in STATUS_PEDIDO_VALIDOS:
        raise ValidationError("Status inválido")
    return status
