"""Repositório de pedidos.

Correções aplicadas:
  * N+1 eliminado: montagem de pedidos + itens + nome do produto em UMA query
    com LEFT JOIN (padrão 6 do playbook), em vez de N×M consultas;
  * multi-escrita (criação de pedido + itens + baixa de estoque) em transação
    atômica via `with db:` (padrão 7);
  * SQL 100% parametrizado;
  * cancelamento devolve o estoque (regra que o legado só *imprimia*);
  * integridade referencial garantida pelo schema (FK + cascade).
"""
from __future__ import annotations

from database import get_db
from middlewares.errors import NotFoundError, ValidationError


def _assemble(rows) -> list[dict]:
    """Agrupa as linhas achatadas (pedido×item) em O(N) em memória."""
    pedidos: dict = {}
    for row in rows:
        pid = row["id"]
        if pid not in pedidos:
            pedidos[pid] = {
                "id": pid,
                "usuario_id": row["usuario_id"],
                "status": row["status"],
                "total": row["total"],
                "criado_em": row["criado_em"],
                "itens": [],
            }
        if row["produto_id"] is not None:
            pedidos[pid]["itens"].append(
                {
                    "produto_id": row["produto_id"],
                    "produto_nome": row["produto_nome"] or "Desconhecido",
                    "quantidade": row["quantidade"],
                    "preco_unitario": row["preco_unitario"],
                }
            )
    return list(pedidos.values())


def _query(usuario_id: int | None = None) -> list[dict]:
    db = get_db()
    sql = """
        SELECT p.id, p.usuario_id, p.status, p.total, p.criado_em,
               ip.produto_id, pr.nome AS produto_nome, ip.quantidade, ip.preco_unitario
        FROM pedidos p
        LEFT JOIN itens_pedido ip ON ip.pedido_id = p.id
        LEFT JOIN produtos pr ON pr.id = ip.produto_id
    """
    params: list = []
    if usuario_id is not None:
        sql += " WHERE p.usuario_id = ?"
        params.append(usuario_id)
    sql += " ORDER BY p.id, ip.id"
    rows = db.execute(sql, tuple(params)).fetchall()
    return _assemble(rows)


def list_all() -> list[dict]:
    return _query()


def list_by_user(usuario_id: int) -> list[dict]:
    return _query(usuario_id)


def create(usuario_id: int, itens: list[dict]) -> dict:
    db = get_db()
    with db:  # transação atômica: tudo ou nada
        user = db.execute("SELECT id FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
        if user is None:
            raise ValidationError("Usuário não encontrado")

        item_ids = sorted({it["produto_id"] for it in itens})
        row_by_id: dict = {}
        if item_ids:
            placeholders = ", ".join("?" * len(item_ids))
            produtos = db.execute(
                f"SELECT id, nome, preco, estoque FROM produtos WHERE id IN ({placeholders})",
                tuple(item_ids),
            ).fetchall()
            row_by_id = {p["id"]: p for p in produtos}

        total = 0.0
        for item in itens:
            produto = row_by_id.get(item["produto_id"])
            if produto is None:
                raise ValidationError(f"Produto {item['produto_id']} não encontrado")
            if produto["estoque"] < item["quantidade"]:
                raise ValidationError(f"Estoque insuficiente para {produto['nome']}")
            total += produto["preco"] * item["quantidade"]

        cur = db.execute(
            "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, 'pendente', ?)",
            (usuario_id, total),
        )
        pedido_id = cur.lastrowid

        for item in itens:
            produto = row_by_id[item["produto_id"]]
            db.execute(
                "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) "
                "VALUES (?, ?, ?, ?)",
                (pedido_id, item["produto_id"], item["quantidade"], produto["preco"]),
            )
            db.execute(
                "UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
                (item["quantidade"], item["produto_id"]),
            )
    return {"pedido_id": pedido_id, "total": total}


def update_status(pedido_id: int, novo_status: str) -> dict:
    db = get_db()
    with db:
        row = db.execute(
            "SELECT id, status FROM pedidos WHERE id = ?", (pedido_id,)
        ).fetchone()
        if row is None:
            raise NotFoundError("Pedido não encontrado")
        anterior = row["status"]
        db.execute("UPDATE pedidos SET status = ? WHERE id = ?", (novo_status, pedido_id))
        # Regra de negócio: cancelar um pedido ativo devolve o estoque.
        if novo_status == "cancelado" and anterior in ("pendente", "aprovado", "enviado"):
            itens = db.execute(
                "SELECT produto_id, quantidade FROM itens_pedido WHERE pedido_id = ?",
                (pedido_id,),
            ).fetchall()
            for item in itens:
                db.execute(
                    "UPDATE produtos SET estoque = estoque + ? WHERE id = ?",
                    (item["quantidade"], item["produto_id"]),
                )
    return {"id": pedido_id, "status": novo_status, "anterior": anterior}
