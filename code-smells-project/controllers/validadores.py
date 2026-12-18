"""Validação de entrada. Toda falha vira DadosInvalidos (400)."""
import math
import re

from flask import request

from constantes import (
    CATEGORIA_PADRAO,
    CATEGORIAS,
    INTEIRO_MAXIMO,
    NOME_PRODUTO_MAX,
    NOME_PRODUTO_MIN,
)
from erros import DadosInvalidos

_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def corpo_objeto(aceitar_vazio=False):
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict) or not (dados or aceitar_vazio):
        raise DadosInvalidos("Dados inválidos")
    return dados


def texto(valor, campo):
    if not isinstance(valor, str):
        raise DadosInvalidos(f"{campo} deve ser um texto")
    try:
        valor.encode("utf-8")
    except UnicodeEncodeError:
        raise DadosInvalidos(f"{campo} contém caracteres inválidos")
    return valor


def inteiro(valor, campo, minimo):
    # type() e não isinstance(): True é instância de int
    if type(valor) is not int or not minimo <= valor <= INTEIRO_MAXIMO:
        raise DadosInvalidos(f"{campo} deve ser um número inteiro maior ou igual a {minimo}")
    return valor


def numero_finito(valor):
    try:
        return math.isfinite(valor)
    except OverflowError:
        return False


def produto(dados):
    """Usada na criação e na atualização."""
    for campo, rotulo in (("nome", "Nome"), ("preco", "Preço"), ("estoque", "Estoque")):
        if campo not in dados:
            raise DadosInvalidos(f"{rotulo} é obrigatório")

    nome = texto(dados["nome"], "nome")
    if len(nome) < NOME_PRODUTO_MIN:
        raise DadosInvalidos("Nome muito curto")
    if len(nome) > NOME_PRODUTO_MAX:
        raise DadosInvalidos("Nome muito longo")

    preco = dados["preco"]
    if type(preco) not in (int, float) or not numero_finito(preco):
        raise DadosInvalidos("preco deve ser um número")
    if preco < 0:
        raise DadosInvalidos("Preço não pode ser negativo")

    estoque = inteiro(dados["estoque"], "estoque", 0)

    categoria = dados.get("categoria", CATEGORIA_PADRAO)
    if categoria not in CATEGORIAS:
        raise DadosInvalidos("Categoria inválida. Válidas: " + str(list(CATEGORIAS)))

    return {
        "nome": nome,
        "descricao": texto(dados.get("descricao", ""), "descricao"),
        "preco": float(preco),
        "estoque": estoque,
        "categoria": categoria,
    }


def cadastro(dados):
    nome, email, senha = (texto(dados.get(campo, ""), campo) for campo in ("nome", "email", "senha"))
    if not nome or not email or not senha:
        raise DadosInvalidos("Nome, email e senha são obrigatórios")
    if not _EMAIL.match(email):
        raise DadosInvalidos("Email inválido")
    return nome, email, senha


def credenciais(dados):
    email, senha = (texto(dados.get(campo, ""), campo) for campo in ("email", "senha"))
    if not email or not senha:
        raise DadosInvalidos("Email e senha são obrigatórios")
    return email, senha


def usuario_do_pedido(dados):
    if not dados.get("usuario_id"):
        raise DadosInvalidos("Usuario ID é obrigatório")
    return inteiro(dados["usuario_id"], "usuario_id", 1)


def itens_do_pedido(dados):
    itens = dados.get("itens")
    if not itens:
        raise DadosInvalidos("Pedido deve ter pelo menos 1 item")
    if not isinstance(itens, list) or not all(isinstance(item, dict) for item in itens):
        raise DadosInvalidos("itens deve ser uma lista de objetos")
    return [
        (
            inteiro(item.get("produto_id"), "produto_id", 1),
            inteiro(item.get("quantidade"), "quantidade", 1),
        )
        for item in itens
    ]


def preco_de_filtro(valor, campo):
    if not valor:
        return None
    try:
        numero = float(valor)
    except ValueError:
        raise DadosInvalidos(f"{campo} deve ser um número")
    if not numero_finito(numero):
        raise DadosInvalidos(f"{campo} deve ser um número")
    return numero
