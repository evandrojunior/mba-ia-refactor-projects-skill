"""Repositório de produtos.

Persistência parametrizada, sem SQLi e sem N+1. Os filtros dinâmicos de busca
são montados a partir de listas `conditions`/`params` (padrão 1 do playbook).
"""
from __future__ import annotations

from database import get_db
from middlewares.errors import NotFoundError

_COLUMNS = "id, nome, descricao, preco, estoque, categoria, ativo, criado_em"


def _to_dict(row) -> dict:
    # Produtos não têm campo sensível; serialização explícita por clareza/contrato.
    return {
        "id": row["id"],
        "nome": row["nome"],
        "descricao": row["descricao"],
        "preco": row["preco"],
        "estoque": row["estoque"],
        "categoria": row["categoria"],
        "ativo": row["ativo"],
        "criado_em": row["criado_em"],
    }


def list_all() -> list[dict]:
    db = get_db()
    rows = db.execute(f"SELECT {_COLUMNS} FROM produtos ORDER BY id").fetchall()
    return [_to_dict(r) for r in rows]


def get_by_id(product_id: int) -> dict:
    db = get_db()
    row = db.execute(
        f"SELECT {_COLUMNS} FROM produtos WHERE id = ?", (product_id,)
    ).fetchone()
    if row is None:
        raise NotFoundError("Produto não encontrado")
    return _to_dict(row)


def create(data: dict) -> int:
    db = get_db()
    cur = db.execute(
        "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) "
        "VALUES (?, ?, ?, ?, ?)",
        (data["nome"], data["descricao"], data["preco"], data["estoque"], data["categoria"]),
    )
    db.commit()
    return cur.lastrowid


def update(product_id: int, data: dict) -> dict:
    db = get_db()
    existe = db.execute("SELECT id FROM produtos WHERE id = ?", (product_id,)).fetchone()
    if existe is None:
        raise NotFoundError("Produto não encontrado")
    db.execute(
        "UPDATE produtos SET nome = ?, descricao = ?, preco = ?, estoque = ?, categoria = ? "
        "WHERE id = ?",
        (data["nome"], data["descricao"], data["preco"], data["estoque"], data["categoria"], product_id),
    )
    db.commit()
    return get_by_id(product_id)


def delete(product_id: int) -> None:
    db = get_db()
    existe = db.execute("SELECT id FROM produtos WHERE id = ?", (product_id,)).fetchone()
    if existe is None:
        raise NotFoundError("Produto não encontrado")
    db.execute("DELETE FROM produtos WHERE id = ?", (product_id,))
    db.commit()


def search(filtros: dict) -> list[dict]:
    """Busca com filtros opcionais, 100% parametrizada (sem SQLi)."""
    db = get_db()
    conditions: list[str] = []
    params: list = []

    termo = filtros.get("termo")
    if termo:
        conditions.append("(nome LIKE ? OR descricao LIKE ?)")
        like = f"%{termo}%"
        params.extend([like, like])

    categoria = filtros.get("categoria")
    if categoria:
        conditions.append("categoria = ?")
        params.append(categoria)

    preco_min = filtros.get("preco_min")
    if preco_min is not None:
        conditions.append("preco >= ?")
        params.append(preco_min)

    preco_max = filtros.get("preco_max")
    if preco_max is not None:
        conditions.append("preco <= ?")
        params.append(preco_max)

    query = f"SELECT {_COLUMNS} FROM produtos WHERE 1=1"
    if conditions:
        query += " AND " + " AND ".join(conditions)
    query += " ORDER BY id"

    rows = db.execute(query, tuple(params)).fetchall()
    return [_to_dict(r) for r in rows]
